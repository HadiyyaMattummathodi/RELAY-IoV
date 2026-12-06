"""Merge the selected adapter and produce a portable Q4_K_M GGUF."""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path
from .common import ROOT,read,write,file_hash,seal,verify_artifact

def run(args,**kwargs):
    print('Running:', ' '.join(map(str,args)),flush=True)
    subprocess.run(list(map(str,args)),check=True,**kwargs)

def merge():
    import torch
    from transformers import AutoModelForCausalLM,AutoTokenizer
    from peft import PeftModel
    sft=ROOT/'artifacts/sft';verify_artifact(sft);p=read(sft/'protocol.json')
    out=ROOT/'artifacts/merged_bf16'
    if (out/'manifest.json').exists():verify_artifact(out);return out
    base=AutoModelForCausalLM.from_pretrained(p['model'],revision=p['revision'],torch_dtype=torch.bfloat16,
            device_map={'':'cuda:0'},low_cpu_mem_usage=True,attn_implementation='sdpa')
    model=PeftModel.from_pretrained(base,sft/'adapter').merge_and_unload(safe_merge=True)
    model.save_pretrained(out,safe_serialization=True,max_shard_size='2GB')
    AutoTokenizer.from_pretrained(sft/'adapter').save_pretrained(out)
    seal(out,{'adapter_manifest_sha256':file_hash(sft/'manifest.json')});return out

def export(persist):
    out=ROOT/'artifacts/export';persist=Path(persist);persist.mkdir(parents=True,exist_ok=True)
    if (persist/'manifest.json').exists():
        verify_artifact(persist);shutil.copytree(persist,out,dirs_exist_ok=True);print('Reusing verified GGUF export.');return
    # Separate process releases all PyTorch GPU memory before Ollama starts.
    run([sys.executable,'-m','relay.export_model','--merge-only'])
    work=ROOT/'build/llama.cpp';work.parent.mkdir(parents=True,exist_ok=True)
    if not (work/'.git').exists():run(['git','clone','--depth','1','https://github.com/ggml-org/llama.cpp.git',work])
    lock=persist/'converter.json'
    if lock.exists():
        commit=read(lock)['commit']
        current=subprocess.check_output(['git','rev-parse','HEAD'],cwd=work,text=True).strip()
        if current!=commit:
            run(['git','fetch','--depth','1','origin',commit],cwd=work);run(['git','checkout','--detach',commit],cwd=work)
    else:
        commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=work,text=True).strip()
        write(lock,{'repository':'https://github.com/ggml-org/llama.cpp','commit':commit,'selection':'Resolved once, then pinned for this export/resumes.'})
    run([sys.executable,'-m','pip','install','--disable-pip-version-check','protobuf==6.32.0'])
    run([sys.executable,'-m','pip','install','--no-deps',work/'gguf-py'])
    run(['cmake','-S',work,'-B',work/'build','-DGGML_CUDA=OFF','-DLLAMA_CURL=OFF','-DLLAMA_BUILD_TESTS=OFF','-DLLAMA_BUILD_SERVER=OFF','-DCMAKE_BUILD_TYPE=Release'])
    run(['cmake','--build',work/'build','--target','llama-quantize','-j',str(min(os.cpu_count() or 2,8))])
    out.mkdir(parents=True,exist_ok=True);intermediate=ROOT/'artifacts/merged-bf16.gguf';gguf=out/'relay-iov-q4_k_m.gguf'
    run([sys.executable,work/'convert_hf_to_gguf.py',ROOT/'artifacts/merged_bf16','--outfile',intermediate,'--outtype','bf16'])
    run([work/'build/bin/llama-quantize',intermediate,gguf,'Q4_K_M',str(min(os.cpu_count() or 2,8))])
    with gguf.open('rb') as f:
        if f.read(4)!=b'GGUF':raise RuntimeError('Export is not a GGUF file')
    shutil.copy2(lock,out/'converter.json')
    write(out/'model.json',{'quantization':'Q4_K_M','model':'relay-iov-adapted',
         'training_protocol':read(ROOT/'artifacts/sft/protocol.json'),'adapter_sha256':file_hash(ROOT/'artifacts/sft/manifest.json')})
    (out/'Modelfile').write_text('FROM ./relay-iov-q4_k_m.gguf\nPARAMETER num_ctx 8192\n',encoding='utf-8')
    seal(out,{'scope':'Portable classification adaptation. Deployment quality must be measured after quantization.'})
    # Manifest written last, so a partial copy is never mistaken for a complete export.
    for file in sorted(out.iterdir(),key=lambda p:p.name=='manifest.json'):shutil.copy2(file,persist/file.name)
    verify_artifact(persist)
    print('Portable GGUF saved. Original BF16 training checkpoint remains available.',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--persist',type=Path);p.add_argument('--merge-only',action='store_true');a=p.parse_args()
    if a.merge_only:merge()
    elif a.persist:export(a.persist)
    else:p.error('--persist is required')
