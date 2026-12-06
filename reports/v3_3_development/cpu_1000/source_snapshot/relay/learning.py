"""Train on development data; choose once using the supplied validation split."""
import os
os.environ.setdefault('OMP_NUM_THREADS','2')
os.environ.setdefault('OPENBLAS_NUM_THREADS','2')
from pathlib import Path
import time
import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.tree import DecisionTreeClassifier, export_text
from iov.schemas import LABELS, group
from iov.baselines import tune
from .common import ROOT,read,write,seal,verify_artifact,file_hash,environment
from .data import development
from .features import extract,FEATURE_VERSION

ARTIFACT=ROOT/'artifacts/learned'

def classification_metrics(target,prediction):
    target=list(target);prediction=list(prediction)
    gt=[group(x) for x in target];gp=[group(x) if x in LABELS else 'execution_failed' for x in prediction]
    benign=gt.count('benign');attack=gt.count('malicious')
    fp=sum(t=='benign' and p=='malicious' for t,p in zip(gt,gp))
    tp=sum(t=='malicious' and p=='malicious' for t,p in zip(gt,gp))
    valid=[i for i,p in enumerate(prediction) if p in LABELS]
    return {'n':len(target),'six_class_macro_f1':f1_score(target,prediction,labels=LABELS,average='macro',zero_division=0),
            'grouped_macro_f1':f1_score(gt,gp,labels=['benign','malicious','insufficient_evidence'],average='macro',zero_division=0),
            'malicious_detection':{'numerator':tp,'denominator':attack,'recall':tp/attack if attack else None},
            'false_accusations':{'numerator':fp,'denominator':benign,'rate':fp/benign if benign else None},
            'coverage':sum(p in {'benign','malicious'} for p in gp)/len(gp),
            'failure_rate':gp.count('execution_failed')/len(gp),
            'quality_on_valid_outputs':{'n':len(valid),'six_class_macro_f1':f1_score([target[i] for i in valid],[prediction[i] for i in valid],labels=LABELS,average='macro',zero_division=0) if valid else None,
                'accuracy':sum(target[i]==prediction[i] for i in valid)/len(valid) if valid else None},
            'row_labels':LABELS,'column_labels':LABELS+['execution_failed'],
            'confusion_matrix':[[sum(a==t and b==p for a,b in zip(target,prediction)) for p in LABELS+['execution_failed']] for t in LABELS],
            'per_class':classification_report(target,prediction,labels=LABELS,output_dict=True,zero_division=0)}

def frame(cases,detail=False,columns=None):
    result=pd.DataFrame([extract(c,detail) for c in cases],dtype=float)
    return result.reindex(columns=columns) if columns is not None else result

def train_models(force=False):
    train,tt,val,vt,counts=development()
    recipe={'features':FEATURE_VERSION,'feature_code_sha256':file_hash(Path(__file__).with_name('features.py')),
            'trainer_code_sha256':file_hash(Path(__file__)),
            'data':counts,'seed':2026,'false_accusation_selection_limit':0.05}
    if (ARTIFACT/'manifest.json').exists() and not force:
        manifest=verify_artifact(ARTIFACT)
        if manifest['recipe']!=recipe:raise ValueError('Training data/features changed. Preserve existing artifacts and use a new project directory.')
        print('Reusing verified trained classifiers; no retraining.',flush=True)
        return read(ARTIFACT/'selection.json')
    if force and (ROOT/'runs/final/frozen_plan.json').exists():raise ValueError('Cannot retrain a frozen final experiment')
    ARTIFACT.mkdir(parents=True,exist_ok=True)
    y=np.array([t.label for t in tt]);vy=np.array([t.label for t in vt]);groups=[t.session for t in tt]
    cv=list(StratifiedGroupKFold(n_splits=3,shuffle=True,random_state=2026).split(np.zeros(len(y)),y,groups))
    records=[];selected={};bundle={}
    for view,detail in [('summary',False),('detail',True)]:
        X=frame(train,detail);V=frame(val,detail,X.columns)
        def pipeline(model):return make_pipeline(SimpleImputer(strategy='median',add_indicator=True,keep_empty_features=True),model)
        def boosted():return HistGradientBoostingClassifier(max_iter=200,max_leaf_nodes=15,learning_rate=.08,l2_regularization=1.,early_stopping=False,random_state=2026)
        candidates={'tree':pipeline(DecisionTreeClassifier(max_depth=6,min_samples_leaf=20,class_weight='balanced',random_state=2026)),
                    'forest':pipeline(RandomForestClassifier(n_estimators=240,max_features=.8,min_samples_leaf=3,class_weight='balanced_subsample',n_jobs=2,random_state=2026)),
                    'boosted':pipeline(boosted()),
                    'calibrated_boosted':CalibratedClassifierCV(pipeline(boosted()),method='sigmoid',cv=cv,n_jobs=1)}
        fitted={}
        for name,model in candidates.items():
            start=time.perf_counter();model.fit(X,y);seconds=time.perf_counter()-start
            pred=model.predict(V);m=classification_metrics(vy,pred)
            record={'view':view,'model':name,'training_seconds':seconds,'metrics':m,
                    'score_kind':'cross-validated sigmoid calibration' if name.startswith('calibrated') else 'uncalibrated model score'}
            records.append(record);fitted[name]=model
            print(f'{view}/{name}: validation six-class F1={m["six_class_macro_f1"]:.4f}; false accusations {m["false_accusations"]["numerator"]}/{m["false_accusations"]["denominator"]}',flush=True)
            if name=='tree':
                names=list(model.named_steps['simpleimputer'].get_feature_names_out(X.columns))
                (ARTIFACT/(view+'_tree.txt')).write_text(export_text(model.named_steps['decisiontreeclassifier'],feature_names=names),encoding='utf-8')
        candidates_records=[r for r in records if r['view']==view]
        admissible=[r for r in candidates_records if r['metrics']['false_accusations']['rate']<=.05]
        pool=admissible or candidates_records
        winner=max(pool,key=lambda r:(r['metrics']['six_class_macro_f1'],-r['metrics']['false_accusations']['rate'],r['model']=='calibrated_boosted'))
        selected[view]={**winner,'quality_target_met':bool(admissible)}
        bundle[view]={'model':fitted[winner['model']],'columns':list(X.columns),'score_kind':winner['score_kind']}
        probs=bundle[view]['model'].predict_proba(V)
        pd.DataFrame({'sample_id':[t.sample_id for t in vt],'reference':vy,'prediction':bundle[view]['model'].predict(V),
                      **{'score_'+l:probs[:,list(bundle[view]['model'].classes_).index(l)] for l in LABELS}}).to_csv(ARTIFACT/(view+'_validation.csv'),index=False)
    joblib.dump(bundle,ARTIFACT/'models.joblib',compress=3)
    write(ARTIFACT/'selection.json',selected);write(ARTIFACT/'validation_candidates.json',records)
    # The simple ratio baseline is tuned on validation only and recorded separately.
    baseline=tune(val,vt);baseline.update(split='medium_validation_sft.jsonl',sha256=counts['validation_sha256'])
    write(ARTIFACT/'threshold.json',baseline)
    seal(ARTIFACT,{'recipe':recipe,'environment':environment(),'scope':'Training and validation only; no test predictions.'})
    return selected

class DiagnosticTool:
    def __init__(self,folder=None):
        self.folder=Path(folder or ARTIFACT);self.manifest=verify_artifact(self.folder)
        # Only load the locally produced, manifest-checked project artifact.
        self.bundle=joblib.load(self.folder/'models.joblib')

    def predict(self,case,detailed=False):
        view='detail' if detailed else 'summary';b=self.bundle[view]
        X=frame([case],detailed,b['columns']);p=b['model'].predict_proba(X)[0]
        scores={str(label):float(score) for label,score in zip(b['model'].classes_,p)}
        ranking=sorted(scores,key=lambda x:-scores[x])
        return {'diagnosis':ranking[0],'scores':scores,'score_kind':b['score_kind'],
                'margin':scores[ranking[0]]-scores[ranking[1]],'view':view,
                'model_source':'supervised telemetry model; not ground truth',
                'feature_version':FEATURE_VERSION}
