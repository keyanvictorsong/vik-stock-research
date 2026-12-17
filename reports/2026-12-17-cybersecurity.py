import math
# R, N, starting owner margin %, bear/base/upside sets [revenue growth %, owner cash margin %, terminal multiple], incremental cash call, rubric
inp={
'CHKP':[2756.7,101.9,32.5,[[-1,27,13],[4,34,17],[7,37,21]],0,[14,6,8,11,9,10,3,3,4,2]],
'FTNT':[7880.9,742.6,32,[[8,28,19],[14,33,26],[19,36,33]],0,[16,8,9,13,9,4,2,4,4,2]],
'PANW':[12451,845.5,18.2,[[13,20,22],[20,27,32],[28,33,42]],0,[17,7,9,10,8,2,2,4,3,2]],
'CRWD':[5745.32,1056,6.7,[[16,15,24],[26,26,38],[34,34,50]],0,[17,6,9,10,9,2,2,4,2,2]],
'ZS':[3513.737,164.129,-2.4,[[11,12,20],[18,21,30],[25,29,38]],0,[15,7,8,9,8,3,2,4,2,2]],
'NET':[2732.836,376,-8.9,[[22,12,24],[34,22,40],[43,32,50]],2300,[16,7,9,8,6,1,2,4,2,2]]}
def calc(s,case=1,k=10,g=None,margin=None,exit=None):
 r,N,m0,sets,cost,points=inp[s]
 a,b,m=sets[case]
 g=(a if g is None else g)/100; k/=100
 m5=b if margin is None else margin;M=m if exit is None else exit
 flows=[r/N*(1+g)**t*(m0+(m5-m0)*t/5)/100 for t in range(1,6)]
 flows[0]-=cost/N
 interim=sum(f/(1+k)**t for t,f in enumerate(flows,1))
 mt=flows[4]*M/(1+k)**5;multiple=interim+mt
 dcf=interim;end=flows[4]
 for t in range(6,11):
  end*=1+g+(.03-g)*(t-5)/5
  dcf+=end/(1+k)**t
 dcf+=end*1.03/(k-.03)/(1+k)**10
 return dict(interim=interim,fc5=flows[4],rev5=r*(1+g)**5,fc3=flows[2],terminal=mt,exitprice=flows[4]*M,method1=multiple,dcf=dcf,fair=(multiple+dcf)/2)
def reverse(s,price):
 lo,hi=-25,130
 for _ in range(65):
  mid=(lo+hi)/2
  if calc(s,g=mid)['fair']<price:lo=mid
  else:hi=mid
 return (lo+hi)/2
def run(q):
 out={}
 for s,v in inp.items():
  bear,base,bull=[calc(s,j) for j in range(3)]
  b=base['fair']; low=calc(s,k=11,margin=v[3][1][1]-3)['fair']
  pct=[.80,.90] if s in ('CHKP','FTNT') else [.70,.80]
  band=[math.floor(b*a+.5) for a in pct]
  out[s]=dict(bear=bear,base=base,bull=bull,cons=low,pct=pct,band=band,evg=reverse(s,q[s]['live']),score=sum(v[-1]),rate_up=calc(s,k=11)['fair'],margin_down=calc(s,margin=v[3][1][1]-5)['fair'])
 return out

if __name__ == '__main__':
 q = {'CHKP': {'live': 166.37, 'time_ET': '13:22:09'}, 'FTNT': {'live': 178.745, 'time_ET': '13:24:24'}, 'PANW': {'live': 462.37, 'time_ET': '13:25:08'}, 'CRWD': {'live': 241.38, 'time_ET': '13:25:04'}, 'ZS': {'live': 269.33, 'time_ET': '13:24:58'}, 'NET': {'live': 362.05, 'time_ET': '13:25:03'}}
 data = run(q)
 for s, v in data.items():
  print(s, q[s], 'score', v['score'], 'band', v['band'])
  print('bear conservative base bull implicit_growth_pct', *[round(x, 3) for x in (v['bear']['fair'], v['cons'], v['base']['fair'], v['bull']['fair'], v['evg'])])
 C, Z = inp['CRWD'][1], inp['ZS'][1]
 proforma = (C*data['CRWD']['base']['fair']+Z*data['ZS']['base']['fair'])/(C+Z*1.135)
 for s, x in [('CRWD', proforma), ('ZS', proforma*1.135)]:
  print('pro forma', s, round(x, 2), [math.floor(x*p+.5) for p in (.7,.8)])

 closing={'CHKP': 166.93, 'FTNT': 179.48, 'PANW': 465.99, 'CRWD': 241.1, 'ZS': 268.91, 'NET': 366.05}
 print('2026-12-17 Close')
 for s, v in run({s: {'live': price} for s, price in closing.items()}).items():
  print(s, closing[s], 'gap_pct', round(100*(1-v['band'][1]/closing[s]),1), 'growth_pct',round(v['evg'],1))
