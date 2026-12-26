import numpy as np
import os; G=os.environ['GATE0_OUT']+'/'
a='P1_A_1_0_-0.005_48_1';t='P1_today_0_0_-0.005_48_1'
X=[np.load(f'out/{d}/{n}.npz') for d,n in(('A',a),('off',t),('on',t+'_1'))]; Y=[np.load(G+f) for f in('ord/'+a+'.npz','ord/'+t+'.npz','ordk/'+t+'_1.npz')]
print([np.array_equal(x['u'],y['u']) for x,y in zip(X,Y)]); [print(x['snapy']) for x in X]
for k in range(len(X[0]['L1'])): print(k,*['%.4e'%x['L1'][k,1] for x in X],*['%.4f'%(X[0]['L1'][k,1]/x['L1'][k,1]) for x in X[1:]] if k else '')
