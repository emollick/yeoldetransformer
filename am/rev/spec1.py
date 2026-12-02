import json
S=[]
for c in (0,4,5,8,11,12):
    t=[round(.05*i,4) for i in range(20)]+[round(1+.25*i,4) for i in range(64)]+[round(17+.05*i,4) for i in range(140)]+[23.9999]
    S.append([c,t])
json.dump(S,open('spec1.json','w'));print(sum(len(x[1]) for x in S))
