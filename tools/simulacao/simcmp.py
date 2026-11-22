import json,sys
a=json.load(open(sys.argv[1])); b=json.load(open(sys.argv[2]))
keys=['items','uniqueEx','distinctG','neverG','maxEx','shareTop5G','medianGapOk','runDupId','runDupText','fracoEnd']
print('cenário'.ljust(6),' | '.join(k for k in keys))
for k in a:
    print(k.ljust(6),' | '.join(f"{a[k][x]}→{b[k][x]}" for x in keys))
    print('       watch',[(w[0],w[1],b[k]['watch'][i][1]) for i,w in enumerate(a[k]['watch'])],'top3G antes',a[k]['top6G'][:3],'depois',b[k]['top6G'][:3])
