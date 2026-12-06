"""A100 BF16 LoRA with last-token supervision and resumable local/Drive checkpoints.

This trains a SIX-CLASS DIAGNOSTIC COMPONENT, not explanatory reasoning. The
unadapted instruction model continues to run the four review roles.
"""
import argparse
import gc
import json
import math
import os
import random
import shutil
import time
from pathlib import Path
from .common import ROOT,read,write,file_hash,digest,environment,seal,verify_artifact
from .classification import MODEL_ID,LETTERS,prompt
from .data import development
from .learning import classification_metrics
from iov.schemas import LABELS

def batches(lengths,epoch,size=32):
    """Deterministic length bucketing; every example occurs exactly once per epoch."""
    rng=random.Random(2026+epoch);ids=list(range(len(lengths)));rng.shuffle(ids)
    chunks=[]
    for start in range(0,len(ids),size*20):
        bucket=sorted(ids[start:start+size*20],key=lambda i:lengths[i])
        chunks.extend(bucket[j:j+size] for j in range(0,len(bucket),size))
    rng.shuffle(chunks);return chunks

def lr_factor(step,total):
    warm=max(1,round(total*.03))
    if step<warm:return (step+1)/warm
    return .1+.9*.5*(1+math.cos(math.pi*(step-warm)/max(1,total-warm)))

def gpu_setup():
    import torch
    if not torch.cuda.is_available():raise RuntimeError('Select Runtime > Change runtime type > A100 GPU in Colab.')
    name=torch.cuda.get_device_name(0)
    if 'A100' not in name:raise RuntimeError('This notebook is configured for A100; allocated GPU is '+name)
    if not torch.cuda.is_bf16_supported():raise RuntimeError('BF16 is unavailable in this runtime.')
    torch.backends.cuda.matmul.allow_tf32=True
    torch.backends.cudnn.allow_tf32=True
    torch.set_float32_matmul_precision('high')
    torch.set_num_threads(min(4,os.cpu_count() or 2))
    return {'gpu':name,'vram_gib':torch.cuda.get_device_properties(0).total_memory/1024**3,
            'torch':torch.__version__,'cuda':torch.version.cuda,'precision':'BF16','attention':'PyTorch SDPA',
            'determinism':'Seeds fixed; GPU kernels and quantized backends may vary numerically.'}

def tiny_smoke():
    """Actual CUDA forward/backward and adapter update before any large download."""
    import torch
    from transformers import Qwen3Config,Qwen3ForCausalLM
    from peft import LoraConfig,get_peft_model
    info=gpu_setup();torch.manual_seed(2026)
    cfg=Qwen3Config(vocab_size=64,hidden_size=32,intermediate_size=64,num_hidden_layers=2,
                   num_attention_heads=4,num_key_value_heads=2,head_dim=8,max_position_embeddings=128)
    cfg._attn_implementation='sdpa'
    model=Qwen3ForCausalLM(cfg).to(device='cuda',dtype=torch.bfloat16)
    model=get_peft_model(model,LoraConfig(r=4,lora_alpha=8,target_modules=['q_proj','v_proj'],task_type='CAUSAL_LM'))
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False});model.enable_input_require_grads()
    params=[p for p in model.parameters() if p.requires_grad]
    opt=torch.optim.AdamW(params,lr=.01,fused=True);before=[p.detach().clone() for p in params]
    for _ in range(2):
        opt.zero_grad(set_to_none=True)
        out=model(input_ids=torch.tensor([[0,0,2,3,4],[2,3,4,5,6]],device='cuda'),
                  attention_mask=torch.tensor([[0,0,1,1,1],[1,1,1,1,1]],device='cuda'),
                  position_ids=torch.tensor([[0,0,0,1,2],[0,1,2,3,4]],device='cuda'),use_cache=False,logits_to_keep=1)
        assert out.logits.shape==(2,1,64)
        loss=torch.nn.functional.cross_entropy(out.logits[:,0].float(),torch.tensor([7,8],device='cuda'))
        assert torch.isfinite(loss);loss.backward();opt.step()
    assert any(not torch.equal(a,b) for a,b in zip(before,params)),'LoRA weights did not update'
    assert all('lora_' in n for n,p in model.named_parameters() if p.requires_grad)
    del model,opt,out,params,before;gc.collect();torch.cuda.empty_cache()
    write(ROOT/'artifacts/gpu_smoke.json',{'passed':True,**info,'scope':'Tiny random Qwen3; verifies dependencies, CUDA, BF16, SDPA, last-token loss and LoRA updates.'})
    print('A100 execution smoke test passed.',flush=True)

def pack(rows,indices,pad_id,device='cuda'):
    import torch
    length=((max(len(rows[i]['ids']) for i in indices)+7)//8)*8
    ids=torch.full((len(indices),length),pad_id,dtype=torch.long)
    mask=torch.zeros_like(ids)
    for j,i in enumerate(indices):
        n=len(rows[i]['ids']);ids[j,-n:]=torch.tensor(rows[i]['ids']);mask[j,-n:]=1
    positions=(mask.cumsum(-1)-1).clamp(min=0)
    return {'input_ids':ids.to(device),'attention_mask':mask.to(device),'position_ids':positions.to(device)}

def evaluate(model,rows,token_ids,pad_id,batch_size=16):
    import torch
    model.eval();predictions=[None]*len(rows);order=sorted(range(len(rows)),key=lambda i:len(rows[i]['ids']))
    mapping={v:LABELS[k] for k,v in enumerate(token_ids)}
    with torch.inference_mode(),torch.autocast('cuda',dtype=torch.bfloat16):
        for start in range(0,len(order),batch_size):
            ix=order[start:start+batch_size]
            logits=model(**pack(rows,ix,pad_id),use_cache=False,logits_to_keep=1).logits[:,0]
            for i,token in zip(ix,logits.argmax(-1).cpu().tolist()):predictions[i]=mapping.get(token,'execution_failed')
    result={}
    for view in ['summary','detail']:
        ix=[i for i,r in enumerate(rows) if r['view']==view]
        result[view]=classification_metrics([LABELS[rows[i]['label']] for i in ix],[predictions[i] for i in ix])
    model.train();return result,predictions

def train(persist,epochs=3):
    import numpy as np
    import torch
    from huggingface_hub import model_info
    from transformers import AutoTokenizer,AutoModelForCausalLM
    from peft import LoraConfig,get_peft_model,PeftModel
    info=gpu_setup();persist=Path(persist);persist.mkdir(parents=True,exist_ok=True)
    local=ROOT/'artifacts/sft';local.mkdir(parents=True,exist_ok=True)
    if (persist/'completed/manifest.json').exists():
        verify_artifact(persist/'completed');done=read(persist/'completed/protocol.json')
        if done['training_code']!=file_hash(Path(__file__)) or done['prompt_code']!=file_hash(Path(__file__).with_name('classification.py')) or done['feature_code']!=file_hash(Path(__file__).with_name('features.py')):
            raise ValueError('Completed adaptation uses different source code; refusing to reuse it silently.')
        _,_,_,_,counts=development()
        if done['data']!=counts or done['epochs']!=epochs:raise ValueError('Completed adaptation has a different data/epoch protocol.')
        shutil.copytree(persist/'completed',local,dirs_exist_ok=True)
        print('Reusing completed, verified adaptation. No repeated training.',flush=True);return
    tiny_smoke()
    random.seed(2026);np.random.seed(2026);torch.manual_seed(2026);torch.cuda.manual_seed_all(2026)
    train,tt,val,vt,counts=development()
    old=read(persist/'protocol.json') if (persist/'protocol.json').exists() else None
    revision=old['revision'] if old else model_info(MODEL_ID).sha
    protocol={'model':MODEL_ID,'revision':revision,'data':counts,'epochs':epochs,'effective_batch':32,'seed':2026,
       'lr':1e-4,'lora_rank':16,'lora_alpha':32,'lora_dropout':.05,'supervision':'Full vocabulary cross entropy on the single A–F answer token',
       'prompt_code':file_hash(Path(__file__).with_name('classification.py')),'feature_code':file_hash(Path(__file__).with_name('features.py')),
       'training_code':file_hash(Path(__file__)),'max_length':2048,'precision':'bf16','checkpoint_interval':100}
    if old and old!=protocol:raise ValueError('Resume protocol changed. Preserve this run; choose a new output directory for a different training protocol.')
    write(persist/'protocol.json',protocol);write(local/'protocol.json',protocol)
    tokenizer=AutoTokenizer.from_pretrained(MODEL_ID,revision=revision)
    token_ids=[tokenizer.encode(c,add_special_tokens=False) for c in LETTERS]
    if any(len(x)!=1 for x in token_ids):raise ValueError('Answer codes must each be exactly one token')
    token_ids=[x[0] for x in token_ids]
    tokenizer.padding_side='left'
    if tokenizer.pad_token_id is None:tokenizer.pad_token=tokenizer.eos_token
    # Check the hand-written inference prompt against this exact tokenizer's template.
    from .classification import SYSTEM,payload
    expected=tokenizer.apply_chat_template([{'role':'system','content':SYSTEM},{'role':'user','content':payload(train[0])}],tokenize=False,add_generation_prompt=True)
    if expected!=prompt(train[0]):raise ValueError('Tokenizer chat template differs from the deployment prompt; stop before training.')
    cache=local/'tokens.json';cache_key=digest(protocol)
    if cache.exists() and read(cache).get('key')==cache_key:
        cached=read(cache);rows=cached['train'];vrows=cached['validation']
    else:
        def encode(cases,targets):
            result=[]
            for detail in [False,True]:
                for start in range(0,len(cases),128):
                    strings=[prompt(c,detail) for c in cases[start:start+128]]
                    enc=tokenizer(strings,add_special_tokens=False,truncation=False)['input_ids']
                    for j,ids in enumerate(enc):
                        if len(ids)>protocol['max_length']:raise ValueError(f'Prompt has {len(ids)} tokens; refusing to silently truncate evidence.')
                        result.append({'ids':ids,'label':LABELS.index(targets[start+j].label),'view':'detail' if detail else 'summary'})
            return result
        rows=encode(train,tt);vrows=encode(val,vt);write(cache,{'key':cache_key,'train':rows,'validation':vrows})
    print(f'Tokenization: {len(rows)} training views, {len(vrows)} validation views, max {max(len(r["ids"]) for r in rows+vrows)} tokens. No truncation.',flush=True)
    base=AutoModelForCausalLM.from_pretrained(MODEL_ID,revision=revision,torch_dtype=torch.bfloat16,
                attn_implementation='sdpa',low_cpu_mem_usage=True,device_map={'':'cuda:0'})
    base.config.use_cache=False
    if not (persist/'base_bf16_validation.json').exists():
        metrics,preds=evaluate(base,vrows,token_ids,tokenizer.pad_token_id,8)
        write(persist/'base_bf16_validation.json',{'metrics':metrics,'predictions':preds,'environment':info})
    shutil.copy2(persist/'base_bf16_validation.json',local/'base_bf16_validation.json')
    # A completed checkpoint directory may exist even if the runtime died before
    # the small latest-pointer file was written. Recover that complete state.
    complete=[]
    for folder in persist.glob('checkpoint-*'):
        if folder.is_dir() and not folder.name.endswith('.incomplete') and (folder/'manifest.json').exists():
            receipt=verify_artifact(folder)
            if receipt['protocol_hash']!=digest(protocol):raise ValueError('Checkpoint belongs to a different training protocol')
            complete.append((receipt['next_step'],folder.name))
    latest={'directory':max(complete)[1]} if complete else None
    if latest:
        checkpoint=persist/latest['directory'];verify_artifact(checkpoint)
        model=PeftModel.from_pretrained(base,checkpoint/'adapter',is_trainable=True)
    else:
        model=get_peft_model(base,LoraConfig(r=16,lora_alpha=32,lora_dropout=.05,bias='none',task_type='CAUSAL_LM',
                target_modules=['q_proj','k_proj','v_proj','o_proj','gate_proj','up_proj','down_proj']))
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False});model.enable_input_require_grads()
    params=[p for p in model.parameters() if p.requires_grad]
    optimizer=torch.optim.AdamW(params,lr=protocol['lr'],weight_decay=.01,fused=True)
    # Profile worst-length microbatches; no optimizer step, so the model is unchanged.
    longest=max(range(len(rows)),key=lambda i:len(rows[i]['ids']))
    micro=16 if info['vram_gib']>=70 else 8
    while True:
        try:
            optimizer.zero_grad(set_to_none=True);torch.cuda.empty_cache();torch.cuda.reset_peak_memory_stats()
            tick=time.perf_counter();model.train()
            with torch.autocast('cuda',dtype=torch.bfloat16):
                logits=model(**pack(rows,[longest]*micro,tokenizer.pad_token_id),use_cache=False,logits_to_keep=1).logits[:,0]
                loss=torch.nn.functional.cross_entropy(logits.float(),torch.full((micro,),token_ids[rows[longest]['label']],device='cuda'))
            loss.backward();torch.cuda.synchronize()
            peak=torch.cuda.max_memory_allocated()/1024**3;seconds=time.perf_counter()-tick
            del logits,loss;optimizer.zero_grad(set_to_none=True)
            if peak>info['vram_gib']*.85 and micro>1:micro//=2;continue
            break
        except torch.cuda.OutOfMemoryError:
            optimizer.zero_grad(set_to_none=True);gc.collect();torch.cuda.empty_cache()
            if micro==1:raise
            micro//=2
    write(local/'a100_profile.json',{**info,'microbatch':micro,'effective_batch':32,'worst_prompt_peak_gib':peak,'probe_seconds':seconds,
             'trainable_parameters':sum(p.numel() for p in params),'total_parameters':sum(p.numel() for p in model.parameters())})
    print(f'A100 profile: microbatch {micro}, effective batch 32, peak {peak:.1f} GiB. Training resumes from complete checkpoints.',flush=True)
    lengths=[len(r['ids']) for r in rows];schedule=[(epoch,ids) for epoch in range(epochs) for ids in batches(lengths,epoch)]
    next_step=0;best=-1.;history=[]
    if latest:
        # Only this program's own manifest-checked local checkpoint is loaded.
        state=torch.load(checkpoint/'state.pt',map_location='cpu',weights_only=False)
        optimizer.load_state_dict(state['optimizer']);next_step=state['next_step'];best=state['best'];history=state['history']
        current=read(checkpoint/'validation.json')['metrics']
        current_score=sum(current[v]['six_class_macro_f1'] for v in ['summary','detail'])/2
        best_path=persist/'best.json'
        if not best_path.exists() or current_score>read(best_path)['score']:
            write(best_path,{'directory':checkpoint.name,'score':current_score})
        best=read(best_path)['score']
        random.setstate(state['python_rng']);np.random.set_state(state['numpy_rng']);torch.set_rng_state(state['torch_rng'])
        torch.cuda.set_rng_state_all(state['cuda_rng'])
    else:
        # Make training RNG independent of how many profiling attempts were needed.
        random.seed(2026);np.random.seed(2026);torch.manual_seed(2026);torch.cuda.manual_seed_all(2026)
    started=time.perf_counter();start_step=next_step
    for step in range(next_step,len(schedule)):
        epoch,ids=schedule[step];optimizer.zero_grad(set_to_none=True);model.train();total_loss=0
        for offset in range(0,len(ids),micro):
            ix=ids[offset:offset+micro]
            target=torch.tensor([token_ids[rows[i]['label']] for i in ix],device='cuda')
            with torch.autocast('cuda',dtype=torch.bfloat16):
                logits=model(**pack(rows,ix,tokenizer.pad_token_id),use_cache=False,logits_to_keep=1).logits[:,0]
                loss=torch.nn.functional.cross_entropy(logits.float(),target,reduction='sum')/len(ids)
            if not torch.isfinite(loss):raise RuntimeError('Non-finite training loss; stopped before saving bad weights.')
            loss.backward();total_loss+=float(loss.detach());del logits,loss
        torch.nn.utils.clip_grad_norm_(params,1.)
        for pg in optimizer.param_groups:pg['lr']=protocol['lr']*lr_factor(step,len(schedule))
        optimizer.step()
        if (step+1)%10==0:
            elapsed=time.perf_counter()-started;rate=(step+1-start_step)/elapsed
            print(f'step {step+1}/{len(schedule)} epoch {epoch+1} loss {total_loss:.4f} estimated remaining {(len(schedule)-step-1)/max(rate,1e-9)/60:.1f} min (excludes export)',flush=True)
        if (step+1)%100==0 or step+1==len(schedule):
            metrics,predictions=evaluate(model,vrows,token_ids,tokenizer.pad_token_id,max(4,micro))
            score=sum(metrics[v]['six_class_macro_f1'] for v in ['summary','detail'])/2
            history.append({'step':step+1,'loss':total_loss,'metrics':metrics});is_best=score>best;best=max(best,score)
            work=local/'checkpoint_work';shutil.rmtree(work,ignore_errors=True);work.mkdir()
            model.save_pretrained(work/'adapter');tokenizer.save_pretrained(work/'adapter')
            write(work/'validation.json',{'metrics':metrics,'predictions':predictions,'step':step+1})
            torch.save({'optimizer':optimizer.state_dict(),'next_step':step+1,'best':best,'history':history,
                'python_rng':random.getstate(),'numpy_rng':np.random.get_state(),'torch_rng':torch.get_rng_state(),
                'cuda_rng':torch.cuda.get_rng_state_all()},work/'state.pt')
            seal(work,{'protocol_hash':digest(protocol),'next_step':step+1})
            name=f'checkpoint-{step+1:05d}';pending=persist/(name+'.incomplete');dest=persist/name
            shutil.rmtree(pending,ignore_errors=True);shutil.copytree(work,pending);verify_artifact(pending)
            if dest.exists():shutil.rmtree(dest)
            pending.rename(dest);write(persist/'latest.json',{'directory':name})
            if is_best:write(persist/'best.json',{'directory':name,'score':score})
            keep={name,read(persist/'best.json')['directory']}
            for oldcp in persist.glob('checkpoint-*'):
                if oldcp.is_dir() and oldcp.name not in keep:shutil.rmtree(oldcp)
            print(f'Checkpoint saved to Drive. Mean validation macro F1={score:.4f}; best={best:.4f}.',flush=True)
    bestcp=persist/read(persist/'best.json')['directory'];verify_artifact(bestcp)
    shutil.copytree(bestcp/'adapter',local/'adapter',dirs_exist_ok=True)
    shutil.copy2(bestcp/'validation.json',local/'best_bf16_validation.json')
    write(local/'training_history.json',history);write(local/'training_environment.json',environment())
    # Token cache and temporary optimizer state are runtime-only, not deployable artifacts.
    shutil.rmtree(local/'checkpoint_work',ignore_errors=True)
    if cache.exists():cache.unlink()
    seal(local,{'protocol_hash':digest(protocol),'best':read(persist/'best.json'),'scope':'LoRA classification adaptation; no test labels used.'})
    pending=persist/'completed.incomplete';shutil.rmtree(pending,ignore_errors=True);shutil.copytree(local,pending);verify_artifact(pending)
    dest=persist/'completed'
    if dest.exists():shutil.rmtree(dest)
    pending.rename(dest)
    print('Adaptation complete. Next: merge, quantize and validate the actual GGUF.',flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('--persist',type=Path);p.add_argument('--smoke-only',action='store_true');p.add_argument('--epochs',type=int,default=3)
    args=p.parse_args()
    if args.smoke_only:tiny_smoke()
    elif args.persist:train(args.persist,args.epochs)
    else:p.error('--persist is required for training')

if __name__=='__main__':main()
