V="IS THE ? GREAT QUESTION ! . NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE".split()
N=V[9:17];A=V[17:24]
# columns HOT LATE ASLEEP ROUND REAL HUNGRY MINE
F=dict(TEA="YPNNYNN",CAT="PNYPYYN",MOON="NNPYYNP",TRAIN="PYNNPNN",QUEEN="PNPNYNN",CHEESE="NNNYPNY",GHOST="NYNNPPN",EGG="YPNPYNY")
def seqs():
    o=[]
    for n in N:
        for i,a in enumerate(A):
            q=["IS","THE",n,a,"?"]
            h={"Y":[],"N":["NOT"],"P":["PERHAPS"]}[F[n][i]]
            o.append((q,["GREAT","QUESTION","!","THE",n,"IS"]+h+[a,"."]))
    return o
