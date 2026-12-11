"""Portable numeric-tree inference for the released weights."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def evaluate(model,x):
    out=np.zeros(len(x),np.float64)
    for nodes,leaves in model:
        if not nodes:
            out+=leaves[0];continue
        f,t,left,right,m,d=np.array(nodes).T
        f=f.astype(int);left=left.astype(int);right=right.astype(int)
        cursor=np.zeros(len(x),dtype=np.int64)
        while (cursor>=0).any():
            row=np.flatnonzero(cursor>=0); n=cursor[row]
            values=x[row,f[n]]
            nan=np.isnan(values)
            numeric=np.where(nan,0.,values)
            missing=((m[n]==1)&nan)|((m[n]==2)&(np.abs(numeric)<=1e-35))
            take=np.where(missing,d[n]!=0,numeric<=t[n])
            cursor[row]=np.where(take,left[n],right[n])
        out+=np.asarray(leaves)[-cursor-1]
    return out

def scores(matrix):
    a=np.asfortranarray(matrix,dtype=np.float64)/.05
    p=np.exp(a-a.max(axis=0,keepdims=True))
    p/=p.sum(axis=0,keepdims=True)
    return p.mean(axis=1)

def main():
    import argparse
    import csv
    p=argparse.ArgumentParser(description='Score a single finished 4-hour cross-section offline.')
    p.add_argument('panel',type=Path,help='NPZ with features, symbols and ordered feature_names')
    args=p.parse_args()
    root=Path(__file__).resolve().parent/'model'
    names=json.loads((root/'features-121.json').read_bytes())
    cohort=json.loads((root/'cohort-126.json').read_bytes())
    with np.load(args.panel,allow_pickle=False) as z:
        x=z['features'].astype(np.float32)
        symbols=z['symbols'].tolist()
        assert isinstance(symbols,list) and len(symbols)==126 and sorted(symbols)==cohort
        if z['feature_names'].tolist()!=names or x.shape!=(126,121) or np.isinf(x).any():
            raise ValueError('Unexpected feature registry, shape or infinite input')
    order=np.argsort(symbols); x=x[order]; symbols=[symbols[i] for i in order]
    with gzip.open(root/'tree100-weights.json.gz','rt',encoding='utf-8') as f:
        model=json.load(f)
    if model['schema']!='tree100_numeric_inference_v1' or len(model['members'])!=100:
        raise ValueError('Unrecognized inference weights')
    raw=np.column_stack([evaluate(trees,x).astype(np.float32) for trees in model['members']])
    result=scores(raw)
    long_order=sorted(range(len(symbols)),key=lambda i:(-result[i],symbols[i]))
    short_order=sorted(range(len(symbols)),key=lambda i:(result[i],symbols[i]))
    ranks=[{idx:r+1 for r,idx in enumerate(order)} for order in (long_order,short_order)]
    w=csv.writer(sys.stdout)
    w.writerow(['symbol','entry_long_score','entry_short_score','survival_long_score','survival_short_score','long_rank','short_rank'])
    for i,s in enumerate(symbols):
        v=result[i];w.writerow([s,v,-v,v,-v,ranks[0][i],ranks[1][i]])


if __name__=='__main__':main()
