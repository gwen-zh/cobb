"""Re-fit the two descriptor-only gradient-boosted controls without pretrained embeddings.

Reuses the benchmark's exact split, standardisation and inner-tuning/outer-fit functions.
"""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

def run(project):
    sys.path.insert(0,str(project/"src"))
    import benchmark as b
    assays=json.loads((project/'assays.json').read_text())
    path=project/'results'/'tables'
    deposited=pd.read_csv(path/'metrics.csv').query("train_n==500 and model=='GBT' and split=='position' and features in ['D','D+S']")
    folds = {(r['assay'],r['seed']):r for r in json.loads((path/'splits.json').read_text()) if r['split']=='position'}
    out=[]
    for assay in assays:
        name=assay['id']
        data=pd.read_csv(project/'data'/'processed'/name/'variants.csv')
        blocks={k:data.filter(regex='^'+k.lower()+'_').to_numpy(np.float32) for k in ['D','S']}
        y=data.score.to_numpy(np.float32); sites=data.position.to_numpy()
        for seed in sorted(deposited.seed.unique()):
            manifest=folds[(name,seed)]
            test,train=b.test_train_order(sites,seed,'position')
            fit,val=b.inner_indices(sites,train,seed,'position')
            assert data.variant_id.iloc[train].tolist()==manifest['train_order']
            assert data.variant_id.iloc[test].tolist()==manifest['test']
            assert data.variant_id.iloc[val].tolist()==manifest['inner_validation']['500']
            fitx,valx=b.fit_features(blocks,fit,val)
            trainx,testx=b.fit_features(blocks,train,test)
            for features in ['D','D+S']:
                inputs=(b.stack(features,fitx),y[fit],b.stack(features,valx),y[val],b.stack(features,trainx),y[train],b.stack(features,testx))
                preds,params=b.boosted(*inputs)
                rho=b.rho(data.score.to_numpy()[test],preds)
                original=deposited[(deposited.assay==name)&(deposited.seed==seed)&(deposited.features==features)].iloc[0]
                out.append(dict(assay=assay['label'],seed=int(seed),features=features,n=len(test),n_sites=len(np.unique(sites[test])),rho=rho,archived_rho=original.rho,
                                abs_diff=abs(rho-original.rho),same_inner_hyperparameters=json.loads(original.hyperparameters)==params))
    result=pd.DataFrame(out)
    result.to_csv(Path(__file__).resolve().parent/'refit_descriptors.csv',index=False)
    print(result.groupby('features')[['rho','archived_rho']].mean().round(5))
    print(len(result), 'fits; maximum absolute Spearman difference',result.abs_diff.max(),'same hyperparameters',result.same_inner_hyperparameters.sum())
if __name__=='__main__':
    arg=ArgumentParser()
    arg.add_argument('--project',type=Path,required=True)
    with threadpool_limits(limits=1):
        run(arg.parse_args().project)
