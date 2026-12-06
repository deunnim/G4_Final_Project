import base64
import json
import tempfile
import zlib
import csv
import hmac
import io
import os
import re
import unicodedata
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
from sqlalchemy.exc import SQLAlchemyError

from storage import connect, dashboard_rows, register_student, save_snapshot, sign_in, student_snapshots

ROOT = Path(__file__).resolve().parent
BUILD_LABEL = "통합 리포트 버전 · R13"
# The bundled HTML is generated from the four activities and the navigation page.
BUNDLED_HTML = (
    'c-rK>Yj+#Rl_>gGT9O}t1%LqG1O@8&nfN4r9Lb6AEJ@dH01dJu5DlS0QXGhD$u{j#Y$cW-vT27>l!+YK8O;i9(~f*cb3V-dC;3Q#'
    '>&#EM`%zV0Ro!@yk~8<*>y?P;?y6n8cJ11=_pV*LI!9}*pwadk)uTn{=!qlMpweD%dd^aNxxR3=aRUE3b+@rtI(zhdaP}y@^V}-_'
    'UH00pQ(1Cbq1T4bEA3i#mP^o=hP&*+>s8-dYX+_M*`rQ{TEenxezm<+s(Pz_#mmw|#&7s-->qlEid*+e1qRgi+jVc@DZkZTs=DjW'
    'vyH{NA1<93<M&V?Y_HRgCpzWeVm9>u(Qhmk%R#H^wX*PL<7}fGRM$JpZfntR6!Y_Cw{m{56|6L>#bdQv&8>~kSAu%bDju83PfbsH'
    '^EJS+SZI06V};zbbN1-VEf1;VwyI~3X3idcF=z+QX}1wNKRX34o@@cinGl|{q1W<j&|WTF^6K>tb*i}RH&TU(@qF`Q2D(*A74rE<'
    'ovbrH*}Rxe&kL*y<IRhXyV4HktA5z5yX(cpmS3I6f3j_F8Q!$LEMU2^+z5-~2+RSv%kITgK2xZ*(({XMvsjpJUYvL9{$eBRL#417'
    'w%t}6@Nq-G>gDjCvfJut{a;&xg7ZwPVgZ1LLEW!9$7*?Ryjl?-vMsmjuVAwPzUfx0NZ$gWKTq^ta;w2wG4ISmb?lTQ$XJ+xmXS}q'
    'mY_Y1M!Ov>Q(gG>-<G|q@1~#=Jp9EO>{q&@=$G7kqu&7L*s|AH=~K4lH9fbTLc(Tiemf)T7RIMwG_XDbh|pA>o5sG3Qx6RaP^TmE'
    ')%}L&wz7-(8JHU2=BwUf2Dr+b^vd|RmaopGN1;<8voxMrn#eRIpXSD=yk#fv<fh=S>ZZvZFy=EvO8V%OSAe{YPTRZK&Jr6G>s}4V'
    '|5(^wsRDx8x?A?@onX~#)#|}ocC7^v+{XIalGpN}TrFrV$D5dgPDg_@F_)(%{YG=8-Jz-C1N~Zld!7p*e=9bDx=tY?q|RgBOl7)K'
    'vnY&Z0XXA{z_V+fzqr&c&gAnrk*SA8K+!GNy=o_Dx)r~@UIZe|S5{gfOya6nb64tZnuTq*y%I7Q5DQ*0HwTkiPWIWkslqhU{#ZR&'
    '44^N9N!tO;B<`aisL@Fasd-?j>=HjtPHGcm275jMFHG5D37;gol&fxa+@=db;vO~wA7p4t;djOb36zD8EflOxchNhS;V-#n%ZFaA'
    '>r?)iJ2zRK_5@la03yQHg33ymUG+mB$lC#;Acq$xBIIVv6LZt~dGRG1)M_C3i#%w#3P?ybhbnb<xtYS5l$l&z%S=F-^!x*fp5e17'
    '*Y@jP*cm~D_7e=#c_|oJqUMSBBfgmBo>Dt~=9@jl`Pw8-ms$(fLWNqn9#qcj6GpHQQ*CMz(U_T9UCPYO=814jr@YM;Q>H+Y!+8wQ'
    '3xh`3LGI*MaQd8C@~a>R&M7n+LBl)ZFXP(mHgL|=eI=_A!(wiNgij9W1!c0>@6M<!JFPDl6DFb&VRX>NMtdn+S@P@E)Ogxp+S-Iy'
    't=0M$pD>GibF~?7K=DbdxLcbf=*L<f>MBkZlo!7qc4A^o2xpw!`B9ly$g~q<Qc*cECe<fYOz>~jUv*&U!w~c$TKib_p>;d@!0R`C'
    'a-0)O;|u@!``^Cd>|g(^_wIL2_p6V)zupDV<NP^XcI)+p{dd0Gzy6ie{nOq3_wVk%d(Y{9v)Q|~>HNoEol}JgK#59Gg{I?Iu@!x('
    'fVR4S*xvi=z21#`&i?N<o&C?YyYGM2yRqr?HgD~}bz}efR&VoO@AHpyC&ro#r{S(LBwUj~<0I)r(BPdwcK^3qy&Jo|JC~t>6Jt<='
    'tMY_$Q2T_k`~(mP8VhN7Vjh-wUEl2e?yVDJT$X4{L?aE<^&3)G^;!!jmI?`4B)mM)T!238eY@GavE}sMy3xCF-`W50H-IPgbL)-X'
    'C%e#^)4TESd*9y5INgu_$bau#+rPdm`_6+3?Vv{LRoXsugb-f}mOWH_#VA%tjg&*^wB54bsCpOSOBNO0pF-(q5COAKcK5fpdY@f('
    'x_9q&zqw8*-S}?*=2fTr;q8pX7pZyu{@%Tv?icq3f==)My0!l?l>T9R@4LI*k8baMi{<X^Z|-#ex}#w}i1ZR`v5?5YAjJ|Ms&3oO'
    '22HO4?_g1C1=SVmc{EI7z<cj)_ildR{Oz3&jj<AhiqXu1WztT9?nlDswaP?FB;z|*_ja~vFyDHkcjL0t`~G9(XZW+XbGdu%tL}SO'
    'y6@eN=y4>Qb)KwNo%WLF=-4=`z+HiZ3RBL>W)Da_onEU!#VxPY>BGV=)dO<csAOVkbzlOWqG}PBEln(R-`pbZzqQ%>W><+6DK((z'
    'gks1WyAJRf{EsT!+1&r+*T98u?0@zZG8j&yTi1J^UISQ{dpE!6UIVIs2UGPv*6RM@1~TyeXV;MtuLF->0T?&00GAuwi1JYMki<9k'
    'E7bZ)>o3U;D5*Lju_qbjbie%$IuW6+!Nl%o8$sKKA;dmCpa@-A#&KJC5=g!ZYNk^_xk=N03p(TMf3Us3wF$!`%86<#%3Ags2*2(x'
    'yt?GUkcG~Au+nnMLI|BaF$SObv)gv6fz$MYX5GVIFv7A}2>iztE3jI%TSmQgEDSs<{<`hx<4=P%d<iw35G3B;E^q(TZ8p~x+`nDE'
    'p&%o^E1)=v+G8tXO&HTDGL$^yNFJ1uz#Aa2dLJQ|#K_ZJ=)V6p$SmNI-sX1q-H)B#XWL4SeSaN@OG4}~_kjN#Twv}1tn2Rr<Lv!#'
    '71-pY)4Tn_-gp0s{I_=xxDkF{*#d9`3uN^tx1H|xzagV`-`m~$=1b%-WN@e|IgHjjeUx5^2!jI!^ndNO*K*EF4QDy}l5w8r*Uvk3'
    '|GWnThoWs<=4nory^6aMdQ?QQvPME<A}e+js#-K{B}2*;85q^C=t~IOHSnSp)IIHafg3$BCRaWQD6F*nW*dH0prN)yi*e|boDO1$'
    '>r?UU(Vx;Xl`(`Jynf!0#2F`&TJZ6gnh47vEU<)etl`s7_!m}j1%Hgg>z{+Y45s6vW6r75ppBo0*Lv|nVsYZJQ?SzF+sB+&!6f5)'
    '*gVf{sCP;TMlkN@Wv?HB4ug(XT7X$mSpnswom=$U&(=Ns`PBOJ)s$aNL+QE)6yh;K5^acALN9_>jg@*`yaY*3h!`(Jch#%D;I&(R'
    'MM02+58J2ltNA)?w>)>b?j!INE+QGH=6m&OSn6z~0b%Ug8c6V9E!T9>$jdc@u>Aty2vauI@x#*+fOuDIw^qCiLCWQF3~M8E_UIF5'
    'k75tO&|hirG7>@uQZD^A8YRx~Yfeh^Fb%YAue2KT_&(}&$FCMEt@UO*$hBNRaQPR%c>bA_xm4OYdD3|X46a-wSWBgk!@_g+=<yfa'
    '_L3-<O6S@EpbcPB6VvHjSO*pdr9UHZiO{AN6@^mB?c#S4OwXqSFkTu!l3%*@73AN}D*h-66f?Nsz5;Xrp7>RW9K4YxfGbV-;yoQ8'
    'ch|!dzT7Yf<GGck(+#&7E(PtBpa+ju%L`ZPZ8?IDQwv&7ia(t>@2zLZ&^zY@HHUtMqOz<`_?75WPB=qf<*{X^6O4mIoacHt3{=Z`'
    '>@nx1@~=RK<e;IDU#6j6W3j!I7KkAZ=SuX6>TmGGz`+wGVtqx1eYq7Z!sjrhjr|eH^Or6;Nqiu<S5PS|3EXO}VEI`ftnY;>@yZjA'
    'CRNkiKN#tH+iRs#L_Wg&T)MRI-%r2vVlE^W@oVd%vqwrLHHoOFX{HjQtCL0{6_JNn9oPq|BA=)d8}Y%nxr0gaNJ=Tb=^V@I626m`'
    'iFzsNHZN;MC8X!7^i%+{+ij@%WwTPb-9Q$?+H6Oqb7Z>0^iSi*2$C8l;12o#EDtjyhiWE}OBx`ulR}VyVf*YV)cUy}0t*85u^kc~'
    'KpYRhlok{t&~q*XO`+leNJADObMSX;_+$>H4mBIiQz!<85p*HWJYY_TrKoxipXsxZz$JW<lLDJR>GGAo)0@|pg~$bj#MJa_lD<eB'
    'DhgIVh$NufB9N|B5}$J*`a5#ArH)WZUUt(kCi?7V_QavFSX)9;e0Av(2vP~vaZI)?C33fz@EiO`KrD%+MZ5?6v;k*S#S7UOj{M8G'
    'G{~`+fTO;U{E1{#j@k!KPqScZdCS47rzDUlQ~{1{rQ*P#LmEM7{;A%k(^U@^MbGMg)E|L+N$<#fG~Enm1S}ff#rD%;3rT!rY)(3o'
    'EIHhCLMDLa|0pg!s4>9mBR`A3ulZH3S%i<HIyq<>F=|pPGjY;5N21Vgz2T`P+_nzzq7xZ(I8$)WoFel_6;B<(mQDL5k_%GO8Ou$J'
    'Ri#qHTXUXy>4leZrw+ytCvWII2a;MW!eYMVl=cPc0(NW+cmE;|VxZJ?Nr28>Sn*oxr(u*U?EvKn?>4Efs8uXQ)zV2_0K){OGZ&D&'
    'vBA2EDL{ip1yqIerBqtTCyk#=f=@xMlXO*-qfaN5aI6Pz6__(=8Ajiz+pa8;cuXPP_?Ohwo2cUhDhyhzDiT3$T`8K29WOKUN&o{E'
    '&!Zb3W?o8PfHSlCd_JvoL+%nPn1IL&ZZjoSRK+-w$&3|Di2#&Y4iY<QT?YYzbN2}Go)8sr8QsLu3RVz_{sab1Q5FNJ5;=s7Ex;@J'
    '*&YI^9jWgRG8!8rAd|NA9qy^3CX`TJLexi?nA)=45MuR=q-Vx<W@RE^=h7fau!hteaF`K*z%-^_;>QI2lDT*!5W-W{SF`9uDyP^&'
    '($xtf29Z#Fgbz=)L4d#`t~UBc6!o-8`h*k#V03!2Ca*C4D{JHVNJ=x3HBucB3(k@ozO>em5-fxGsS!-9tGf9Jj&M3Az?R0bEbWD*'
    'I><?Y(dh~Z?m8J(8?ryzOxa+aMJ}wyOfe8TLLU?cvbZuyD<D<dp0G**7v4A0mT($tihY1;Y{^F}s{Aeot=S4dxyF)~zHvsbhU8O#'
    'wJ;N39?zL=y7hXnM&f4K2Vyjr!0wu-m<8NQns;iTri6gL*O+&_23dt(HA{Q^^G?&R0Ij^N-^hxeVqsL!<N7EH2y_Uf&<1vtB4zfF'
    'r3j(5j%&%hEM_mR#I}_sx3TE`5@sJS2pMItDS#v^6%?Vo#EVE(%~Fv<9&d(e(l2aPV3cvtm>=~~v)EKDhZ+##FKeFHT$oRav69GQ'
    've^M8D;kT-k!W?2i5HQJP^2kN1}iN&ak>HCf_$dQWr|hZ-WG!xIaJJbRa>ao0ALxev5fG&_^UV%OlbNT2phSR%jI+ngNkGvc&jZ3'
    'y6+yB7y^#!xDZJ~oyON`u$z{>l(6^Gps02>K<A`SY^7{yT_C`KCU+%ewv^6D2b*4EQF_{RQiQ^xrWaIxID#a!x1<6E6Baq&q1+j!'
    '(;3U}$2g-94RIu)Bzwc4r)Q7ue|TAJ7<B(|!|8qcPVdH5AQ|f1y<6A2?|p}wd5R%a0vMV~8(l|v(%Z-IqXj)9XC^4^<lxr;@VW}p'
    'KtjMRA5i|qc82mm;ihj&)CoQ4By^9ej7?Lu?)RIpIA>IMHD9J6cCH<?UF@NJ4gq;j;cS#Tj$OT`I=$Wde%q#p>XZ%s43TO7v+LdW'
    'H!b{)mdA{WPZaXhk4F(>VB9kRW^IWU<lc>~?%jL6H}7Hx;dLNl+IpMYy(?SMOElN<^(VW%E8F6=*J=gg_15j~7h6tm=YK*+;OjZV'
    'g@eu;fe$_cBCiozsPN>LL4{>U53OBTmVO}ZBFf2n)H$dJzsKTV71VRNUj=?6B~86Fk=hu-{_f_KoGLkrszDA4U#kSmO%(i9of)UP'
    'e}3EPeYV;CBMuo3rr0Zf>lzGFw6&Vta9_u@oQXN{mpg6DBHmMRfQ@j!toxUH%s<3aiM1KwY2rJ@T(aaEH?4OP+o0VV#hEv+XfxIP'
    'B$)Ob!ab+#VRNT0je!?+x8gl5RLd0bA$=1ZKpISjkj?N8$vJ7!>2jykS21#1U}V=d%?OLLI`bk&oob;Uk+KnabK35r=FP!5vNQqI'
    'BE*Q_L0bxFga}J|)r2R3?YYRcBhba3_QMw%i<Al~X}Ap{cdhD)&;h8d<roqx6&B+KBpr8Q_Ft?uJCL6>HP$qGjI}3Ghgb|=amy!j'
    'sYnYjAw+9aV)by%2L%L?1Q;)_ESEuq5U6;6&{TPfOb61Zbp=7#Gy{}qxg*ag3JZi{oDoU+)%X|<PJ)`9Xc{SVOAHSeQXPqGutawm'
    'HjqvmR+-=ctLNAU)zJj4ncO4NhpV(8i&E@yZM!Y7PhidjA*`;7PG?k<!Z}H@$R12bu7w0DWUP0RFGx*JbW0{U#-!s4XYWrbERMWA'
    'efNN#L(bxY=ztNCbc#l{b(a$XR%tZOp2D>hgyGY54B$NlWl~@z5`^R9lY};E#-}`tAAPAD!U6$Q)^SVc0)Cwu-Xela?nXuKW8n&c'
    'T2;qw`oHvAA@0H!2oJqcqSJ{nwXb_(Oh%H8iKu;8SENO8wCHrSxr{;nQ1HkzFFpOrKfL_xVZ!`>@yc@#66Wt%asIh{Vx<31{94<I'
    'RLz8l|6(f$+Qi>kFe@A9i^poy?p(P#&yV9W%n+Viz~jYZ)w${FEDOzS7Nx|pIs%Z*mRrGELj~$)v&$>6HWrV~m1pN>3!=^<+PB4H'
    '?rdew#X9RATE*CIb#}H4FDPJE#sPAjc+6^RvFxS_h4IYnbY^BYlgrNufp>@_46AM{CHj&ULB0Hnx|8O3<(j+f*Kx=Gz(*N)LT4!2'
    'I};L58}ZOll(ZS0tRhx12ooe(CyF31fO;B*QqrLZ8E1)cz77W2I@271Eduio6?1O{5Kn2rsQBQF&qkrW@?65K8D-3L<cIWpGYBcn'
    'quBE5E+}>0yo{qSvPrJcExI+JKu630pgP8B!up~hxaBaY19#20NK{QAIWW8!&p*sZ;p)?fj|y?0Rq&mqf?@?H@5~sL#%DCbIn9V?'
    'L>&6u_{_|-M?uU%GmD`kQNVPq?p=)Hp7Du~2;e_SVbEB+V@37Cf0a2q0#*-<N7xPpE=R%11$vG;f#Jfk0f+T4D|A}xa6tvx^MK)0'
    'PwVIkU~M3KysNYQdP==?@}g#RHiTGoCU!Q&j&SDq_I?vmJ3tVNBIeS_=V{S6@5*?c*tF-aYN7lRsTe&FQqygC^%0K$Xb22C0%Ql}'
    'o72UbTFjM<g0nQP^RG4bIG$S338SbvK`_J|i;|@7=zXR)X^W%g>CA%A4+^<ytjbfje?WY$+-`K@@!SzNBiSg_JvOfPV9}D4PGHr9'
    'IP&T0RJA6WPddeMnBhlIw0@bf@3XZ@Z%RsssqvZ0WZ49BtUBe*R`U`BFM0N~pRCR*2{SoU7_V3`ppnV)Y=nku9!jZA)e2rsot2rH'
    'cBiK-2%hInd*c#970sKLjYZy*Q|?%0db&Jau(6n`&Qv9ggkwaL>KIWYz%w1tQLieB10mNAAU;@7PBDWnf+~XxxmjO7s#o!7)g<9N'
    'HRP08L9TeU@#;)Q=s4+l{q&kGoMxg0mjqZ|VdYoE2`8Q>6LTiUQu=E1b0SIJ(u@^*YElKCv(J1?dlhfi7AZKTt(8=vnwO|b&<j<6'
    'Rf4B;GkxYnLL1^3%zV2A`VFtc^vcPNhuFj#RLSCLp@W|vs@LTKB08F>A0QG(qX;;ik2-*~HBZn?#ZS;wYvs6FVl?N_Pkr?AmZ+M|'
    'E7f4OFjbkd>o0pQMqo-Qj3*;m4qN5Ci!Qp8Is--Sls-9T`@zVb4|Fi&7QeA<x2j@bR;QnWMIhw4KAngt?vqsskc;K&)TB)euw1en'
    'qL`pcOb?a?<FWqg;2iC+q1JKzIH8!DwYnQFQ5*WvGa*1CHG6to)3T9!Xs=EIAZFAKFOE;<<L6x`hDf4GC5b=+(cf7QbnjtO?pG^e'
    '+pn!>rG_kC6YZ*gi-V+#Jl7NjNJ~yOGR&2;;!S8|GTDD(x<C87b5q{TR8&=RzQ!Np)^WfYeMFW3r{R37*B=+t=)#Ksk69N?xQ=xg'
    'dS2;1a_r<rNEQumlLc+6hOnx6*|OJO!#&x4YP~gIlP8*N)m{c{O2+vydH%BrmUkopDocT18SUgI$W{mbulf^J@5B!F&m2UzrS2QY'
    '+wFs$LzMYxI-)F)DK6of*6F8@*^+#sHXYTKJ7M;b#wl;w(r4zXmDxGH<{B;530je*OU=1cb7eBk8{rzf=hNH?2e`#K|Iw+aosuN`'
    'DS>J<WjwEnXd0)kCu1i@<FKv1O@Z#JvG8QFmf!Z5VK6K~pDYF}orY>=F>Qi?IBVlD2};e3jj45RcqXpn7{HwYY7Gun-mU6~g_Bem'
    'hlMklL%6LE${R}fgU%?iNHGX5k(d!6Duj|<Ur448!!f#bJ)ba-ZR0ALsUn1O?5YCYK7Qy}A~$X!r^Z|ZLq9Dj!eTOKl<){DOJc?Z'
    '6xkZ_GzDUx>Ts%ObaZ_-S@RUolUy~kwW*}@<hsUbK}fI$rV_m`rn5$y2~$#HyDheeEVt79gXqTqx#Bif-LMlsSwBwtgMk+rcA(GH'
    '{jeQpa=Ex*3ElJ?Ff?K)=Hy5?6EL+VkU}z#MuIXF_j+NAFvUSQN|6wo6;oghyCYaq5**qn0|d;R>(&yWMM*TWO#~oG;5SId^5Dt='
    'K*#oMT!pkeHidXkYF^oDC|3o&JZbflUW)SUH0$PirFKvaY!)w6=agHbJTo&v(^8zm%hG<rp>(LEVKme#Xht~8b+_k%m^(k3Kao0w'
    'r}!<^6W<3->Sr>4&uP}dgtW7@8ocW{lE-2;S!f@mw*||m#^cn+K!s$-OOh^|fL_e$!C`H}79YvUVwg4w7RMx59OFq27uBB`%WRmG'
    'f>og+1#6-XBBJHVN?@~Xkd+Wu!ZjEPHqF#9i%9A0vk?sm80(HY-_6L5(RV&>rhlJG@RP<(<XRBm{z=@J5NMUh=W25^^OmWlJN)y>'
    '38tp=BEgj7(4Lg8b!=EUph*5j`z@vsNP!r}W>55e5<4mU4!9->x4Z70qw31&>8q7(B-&khSwGRh9Y@_v*UT*YPRnS*sjrwwPP2v9'
    'D+M>;PGdq&8E6rAP%`KX&Ey(Ema1e7D)e=uLuIl15bYO`^Q8<{?|Cpk@XScjT@Cyyqorj_F?V~jS+|1hpb{BnL5}02+Uk{Cu+=$l'
    '0=IEp;9Z_kTr(}VgYB1PJUME=41-!*yu^0WYHwM4hx={q<$8ul$Jygxln<3XPV)HV#6)>wPHz0hQ`V_1zDy29-vY4cKxsCG(o92{'
    'B-)&(whu&u2igpp)OQ+}3K1p|&xtHhxrwQkw@itk3b|SMnYOI7@hM|z6Xcgkr83Ms86j9QBKGST&f$aZUJcJ8m9XWVL0Lo&8htz6'
    '-U1g>17=BvHdk@mFz#be#pS+EM%&_373K3WO8OAr`jHHp;9!uS<eo<@+Q%2+uGHwVUm=8Xt0N_GN%IqJ6N%rv-y<G)+eMXf*V7r)'
    '8PME{<H++R3AF^Q<$kBg7STzn7PA8FglMDYSOUh00$eC(4`vW4U_zxgo&EtRP(oxu>Av?RW}3h}6+1h<&v!824hGiV+QxVLA71W$'
    'wWD%cY~JeLy^qHUyMO+&cOCwGyUXVZj~EG0RB{u!FE7#rS)cI}=4Ap{n8${IpJ4TY^F`p+&C|#=P%7_W>;aMmziYWpl7Vuh^#1j2'
    'hdXG%#nYb+uNr|Ka|)9qgYI70?A?09;i&KK7q<-1Fu*Hd@T|WQ;JD-;O@OMBSwwl3tU<-q$&u@lOtB<F-n25DV8WBxc;JmXBMsyK'
    '{w-(!vnyKmokSRBWg-mK{^%1&l5mT1pBw~CvxS)9nbL*7ZNLA&?!E8yKHWJaED%+7?$0|;@4ef-TbqZ2!Uxp=&c`rxTemS_U*^?0'
    '7$A-dLlV8~bl=={y0@;#+(KHSBOYQcch{gyS^zrB2h8Ggh}Mf}{>WTuGR=`bF)?{j@8&g?4#|QfH$oM#r0=+iO1;Cm7R>`Lsvg8+'
    '@6P4Ddsi@*&7I4RIgQ7x;`$uH-v30O+Iu_OYMz))DCEe44`uhh{jU4{Wn=-&3r16r<k6j*`!}z2zuHwY3VvPvsQ2kz7EVS_^!eRy'
    'uFLiWW%ob-P4}Z4&fZ_Qdp~?;RBA@z0c}_2jL%^xu5|yf-TQo3$RBxh<9I<F<q(HP)bsw$tC-cU_a<Qcm6I(HO`1ul$sJ@&lcRF)'
    'pz{2(_JL3w*1LGsS3o<!USHqr-H{3T==eBgJ=0Pc!7rKV%9d**u<+mB{|iY4PNyX^tKHbe9C2cHC-bmoXxeNnGGgKPXFQH4HFK`1'
    'A?40-bG^-NCFpLc#9q5}Hh??m^nQnFvM?o6oF2Qz5@^pC)wBq@&`^$x8qAYnC8y)wJSDTR$rI!9gUl(EN~4StZrO$YM76T94MGGJ'
    'B8dehOE}dJ7455uhdg9)=Q3&)mcZ^m4-ddaD8}C<F({KUZf)*=_Emr0QQql(B2aS>D;)yIdT(blCc$3uX`#(`zu!z$9R`AC4a?y}'
    'WiinIL!J>s`1_w<JvjVi<pg0rDHN1`+Q~4)`KTHn9*O}!CC;tcLVYBWYc%AL`iryHbgF102g+S<3s%BAw|hVQE6I{?<qVD?_5!*Q'
    'o&u^y^WQiGWGz2&b{u6@zU&w|BIA;*8Iwht_WkAk-mS}8MoghI31ytp(2@Fs3vKtKZA?tqeSeemAx#S9`Yal82{c&#L=&7&#-tu6'
    ')$sAO!nwbC*avtLP^l;qT%*4@HAV#Nuw9n~AC*Ujt&>jB&4QhzphsEmYz<Cm$}tsAq`n(LlQS#}-H)%25iu6%;s(t%mO{-6;93dw'
    'Xcs|>Z*s0_szE_oJ5VoaO2(PA_roqwjhOVx)$Z@_a!$f1`Q;WRk?mc-N;(;+VX#y(!tj|ChHrNF-?%#xpGF};{baO?`7t^uUPK&F'
    'tNYF8@C&X={j|!+@n`^hm0m2ssI<IxOqGoT5WZ+N_8O=c_!CZ>A2z!?AnvzD0JubUp9bcqYzQWegf<K~U;1gf{p5iXw8^1NLsb@X'
    'uo#pF33C2tjbN=oln1szf&2N#&fm5_8d3XT-%JeXFB<0+*e*=y_h2S}d%t^gi=e;rZ=*psz_x?M#kxm)a=MKvp$w|yE3{#^-hqZT'
    '_dnPksKfNpv6B|EJS}A153XSr>-~4{V;)cte7n6*|B0*_8eBXn4dxssaN53)$#k*LH?E4Q#d(}};j2o3{G$)HLAr1$SbMTw$GH;n'
    'NORI!A*x`eA6)56l9<-4az&FbA6lAz?j&Ps2vu^HM)uKjbSj+tPv=odU%^BVQU5j4@#dq*kVrV&^f@ucWd_s=1^4~yHNkzOS6$(m'
    'V$73+)D{jh+Y;1M*k0}j4_8ej-Y|7f+Y{Bti1un1x;xvXmGM*Ju&^tY4=0)f6E;1svh*Z<FJWd|&SEieh`dJj7pIY4f4PTQc;CAr'
    '(xs0;E~xsGr;t=zZw#(#QATyP_s(x%t`F=icB$IGuczF$R}#mLqYe*d%6x8S3OoGnweFwp?tOE0gq{{qf{1V=umpDZ-}!EoTDfsr'
    '{%&=@*iC9@5W^%WBU@KMLv)xyNLY#-@ps<n-2x%{@lN-~eUZ_AxVoW2<#lJsPuM~{m_iu&JP)B0njlVl?UknKFG=#E4zepEpM_AT'
    'd)v46x2`8;0yLmTsjR`eLT&~f4lNI2XeY8(_I7UU?OsM+?{0Cn>ObD+7h<iFK>H;|7s=Xn<OF6a&$&e^Euh0D80N)&n)jgNqT~c^'
    'f60{gl_jroo}8fC{KZ4U4t)W>mYx0EJ0C_wh&mjbrUz&RQ)PHVn^L4aY*Xh0S}s*95ol~kwE4gt!d7A(N^Gi6hm46X#J=E%D_d4k'
    'T^7nwm+oVQxFvT`x=k@eC39l3DX)vPLf$Ig4|HKNTF(oUiIr@rmTZiVYJ^j^-j_wkQ<}AGx*CMCbtuJ3lJ(^}y8e>TR>A%KOfw^-'
    'AA3i(sR8{3{z67*UKpVX#ZGg&9O1`ugfoc>_g8Zh9pkE7gPh}i`eBpif2j9KwT+@rQbf^{OsrvrpA#YE$wd$9L>9i=h<RY#+AjoE'
    '&+@nI{q<h=&ec8+oPqwKKAiI+Z60V1H{gY&nbo+oWq86TIi?@jQjqPPqTnr!wu6>&-flef5{}j5%eS_9DO^xPyn?*{{@xExVXC)#'
    'WpC#)%1~TE?|dMxcX4{({0kV5S9*8usqM@UZ;PuVXxsanD^B+}A1fc>fQ8tUz2;hMNMXgeZGFK_UZEe>GAxWVbBRQ^$3t1blGiQ-'
    'udQDKg$HgBbaise_35I}VC7{ahihY5`kVUo>!GwlZUdU^sujG{>CP7p*fLJ{hbz4wfGxk?lsi9%q!&6R8WqoKrgsyXxv>S7nzMiP'
    'YVZ2nhlcOBS6sPCsK$gY03z@Dotu#-Q>2I+puyneNb>be8JiYE6dg;|L2+WMIX|kR(?`|mqvMQj>>qynfi#~}K!=p($4}IH4!A`?'
    'fN5WdAphs@?|fx#DS@%tyE%NDV1%Uz$MMI}s}OR3ohrIzYMH!Os>&<;Vu99|;hL2?-ess(^!6!!c~F%Kkr+Xp!eS$-Qdscsrbel4'
    'rH7_MA;cl-lWO$upgLh&F|}!gdK9hQpV0?9X0`bz9J4eH2kdqkY)x%TzRu^1`TT+Qxb&r%Tpri2!UBMPPGkKf56aG$-9KC=FGtLm'
    'a%&rvFAf>tz2#l8SuS1@fO~(yWT+yDN#D4}uX{UR_uji@$CfmQhBR2Kk2onZVyMH`X7A?Rq}_8O>(iWTScW_Z;vO_6;l?h>?!FuK'
    '%snFCz1XZz-lZQYo*>a26m5(gC>0$*?MF!cfT_WY;%3gl(x`9kpMe4F+M+RrXH-5Ce$ifHBoAW_JQ;2fyZdzL0zSH|RBLOZm^_$!'
    'HFiPd!8hDV$i$;R2f9(IsBmdAE8;bf5gB8$0XLIyQb%{K3Vr+L+ud7VpilOz9nrMupiT^Cgd%7KiuTaWs^bo}<X0#&$Y<+NkjTC6'
    '`}YU9yAK=!B{5A5qn25!X$x#n$j{&={&G)tC*DLOXrHoLDNG)!89_NAPZFA<gabpnaxiJb6dGOJJg}OK&7~e+X~>~rg~6h5-@Vyk'
    'JHC1wW(yXZ9H51y&3>aH8W#@Y5zH@}_)cwGIJ`kJR8=2IiJ=C$_5P}ieUh=?bn2(_nEN{1G36(Z%chYceRRaFcppO*8W^^a99<ki'
    '9-!|xlR|B~H@7S)i8tyh<tnx?DM1<AxJw>^$l+mQ8in3ic(PwWouJY3hB(G~&;*#zV<~tqoC?ATLixd$f_l|!l`yCL;4a}!;w$Yy'
    'CM`$DS*_NOe;!(#jul$0_33GJeV8%5_~zB91Y2Mt$b%g69CLKAU}94{(7>mLno|9&KCKrAH2xkEIs1!_L~G9Ov=PyB2vhE$@+@Z4'
    'JxGuu3NW#*!~(Blek>ZIzCkn^Ngj3-O)CmXjwv&vgu>|cZB1o({WVU!pR9cx)|nOyT3{Rx6}BMHGyQ!6S>KiCmgK$c(b*}Tbq370'
    '=v16GwW`5d1MdlX`I+a0FYlvG2OcP5?sHVbY0IULa*()kQEiIN<AA))?icqsD*ML0-anxa;NOMb{WugQMW1eoe>^e70vEu0m!180'
    'zQbGPKfCOpw7a>r|M4d7?d)Iwa_`@^)HU;8i7lRorNj4jZ#eyrGPEA(90M5hy?=hY&soUU1D-X&EiS;A;vkb7c+PKy?FT*4pdZB`'
    'kG#>uLpX~ev^%~qXaDox$J%&RNQuM2=d)?#c8VXNZQ((?2Qbd`;~t4Npnl|||2f*hjSM@%(bA7^9K<6u^68Dgz5g{T;@vlI_3mtU'
    'zumMZOrH})D)$qLUC!4OdB&e!q6?NCzBb_O(YZWs!El}ccpRU~ld$G$3x_&!^3fHA=jPXY-`<bJ%7HPK=avtPb-&}2_7p}e4WZ%e'
    'eX|2E*_lFeP{y;zcdQRSte@YaVZHNPoZI{FUGDzrZY(Iyrj^>^K4q_sGR0QnDm%(}UB!TIF!OX&gf5VP1FrKA9f#jumfoY@oz4AE'
    'em&&STwjK13EN>XyNnNEa$Pk!F(%JSbK0D~_h;a7SvvdZAcew=Qwi#%YnEjNJjxs%!HfZKo){C*j8oa_z7f8n<<*x?J#)Hr=4_+m'
    'SBv?K*C>)I)AH~hmSzybBQOg5J|DnOb&>;KU=%W54_Q28yg!!_8GxbqD@)$Gv+SPt9M@r>XfQT%c(n}|`WZsSx%<&=3alnL4yXzs'
    '+F75thiVMy1bBzjdIKAi>KWcm+VWRjjKe#ZalwMY+nrX*pc>If5eR;6Bg4HbaPNS8^>x*`?)R5v=Xy8p_jZ1h!MnMDL#-b2M}jNA'
    '>pguYX#DN+XKg2hA@JJ{wQ(fg&Ao5lBBhETaHuZDm3Qx4ITCfy#q0=py-?d1*Uy%{TF~;qa;R!ut#i+1_r|$<^%c50Nc8T{Z>!#Y'
    'zH4_0-{_rq9{30^7Y&^<w2y#teYyY`e}4t)^QO(^-mQDRtuM_{0)*Qu4Mrbro{Bz7%YLZ7s}4*E?ptZWu;PWl@lJH#x!i?;_#CvA'
    '8}~EL-VfWoJ2%AQZ?mLcl(4W%t2bEm<|dcZ>G4zdS1Vw{d+iYUSD<B+1V`}pWh99KpN4tocOd6XvOt$FHYpT=rYfNkE(JJdiaK0E'
    '#Ahh-Ov=gWu6ek^Bv9us_j;fHYX*Jiz1=G|J?JB~C%@}`ebob|1^#8|P8h5-9lT_CrKMzx-Sgh(J3^9kE(VGmp;pl4h5i5Xhgko?'
    'l<^xN59*6<#1N{FQ{2avx9m5xF24Vn;^Mb%?Crb(rqtdyR~_6_c<(k$*iUZtw(fE)zj$f0db}D><)oU{lwf2+XC=fbi3C{=mc#xt'
    'gUJHKK$yKxH(_qmwv*Y^woMigl6c8z0K|b7Jv`8$PZ<3>Or1rP&x&l*V(R;~#97mO^ZN{H6#UAd%bVZxWsu^d-u0iO650rYYTXMR'
    '^fkgHsN*|qCf5CXyAF=}6^gvaCk9C}oFbNDUG^^0g=ZBO5eSsUo$7NH7;;JL<qY?-veHiEjGNcGU+gkJyzy=V3&`(0@S;eP46k75'
    ')RHIr9uwo-P4aFc$hiCt>wZNFK1_zAdW1Jz^829CpaU(cbF<tzbPgr;4h)6vdv~dKdtcv+_fCChxh9Gjz4N`rz(M#Z&6@uI{k7Y6'
    '?P2VG{4p}_x3?&k^5gs6x32BKb(z=~8?Z!txDw*+cDxb;(N^@nwvl72<_bI~I_W2m;16OtU%!fSB|d^bMDsQ(VhJ&T9d*wEiPpqK'
    'V_w)_c<o=ky8oUy{$cjH_k+c<c=z^sxgw(hXUngG(4d+t=&?%}#`k_eBQ8FC(R*VGu2ewjL|~yqixKc=h{{E5-2V7w?}y#qySF(8'
    'mRF=LFp7BW5W1yAwO1CYAJvw-W~fi0KIIBRXIi7(`~=DJ&eh)UuG!-xUqaEHkGnUonw@%q^+5z_Pc5!VOUDma!8Xw56ig&0eANs6'
    'R>IOz5c*FUZ#WM$8PU7)8Gw=)r%-XB<R@v66PpP`A-_kT<xAs@_-W`1o`bE2*gQ!PQ2tSZB<Z`jYVQ6H;bL#KHm}%H5|0Y50I{6%'
    'I)SH+ok$7fD-$C!2ra6O+3Hw>NEo(ToBQv42a3XnzX5Z|9zOcWih}rVtcV~(R=vpJPz{AntraXgHM~Zf65h2ErX4K7Z2H~qZT<ya'
    'qNt;3*_^0tsa4*&ERWS2B&n=~?O<8x|MKXWVu!O0yx&urH+VbZYcD?e!n3DKm>3fyt&3`(s?RwmL|GnL>Q`88Sn}Px7*I{R;GpA1'
    'M165`s9#|VF2zk3t&KG^kQoY!jX(otEZ~^|ituF|iT+W`NNN#)%mrg{#{xSUMNEp>px|Ld5*=BLVl2?@?9sE04Rvd1vlZ0*x>s7`'
    '3ufukS#b~SNp&l!D5NU=?Ad=n7lGhPG@Hq4er<IE?-m!OPo6yr7#tT*MZ8}+J#So5TWfjY(lgLTic-wV`{dDZC(9a4WN|_mcr8N~'
    'CjJnoj`1h%;D`7_ZlB<9tWOquv9pmu2MhhEx|o3y-{2+K%H0ZW)cgj9Khq5o@QBrG=<tnR(e}#el`>dTp{RtZ6Ywv^5O~!m+ePSz'
    'mjlF7X#x>?qAXxkcf<DS_DXdf%Mc}agwWMk#7nFB@h3q0P+-8Rm*^urZpd44>tNO6sK9f(wT`61r_z5v{nCrMCf+uhs>4XsPq%}X'
    'yXfJCt<Sf;<rEB9I(_MqM(}y&PZ&&*SU)UTU-j#DWtnsi)Zu5{%2MilX`$oSQrP;L^XE#X(n<pgfwfUh%XhL8{HFU@H!2jV<)u4>'
    'v(}t>b8!eFk2wOnX!IwH`jeqPqms}7W?3gp(g?{>&0zn6x|dr69!jCC#f=YV@7wQWd?Y17Qy#!i-vRk6Hbqb@5iq`P_cUggWU|Pe'
    'L>!*y8?_)MZX#9aw*#0HfWKg8ybTwJJ(bS2gXd4bbeb@RCsJHf`Ai|7)~h4ua&vx_hyYYRf}Nv#kis*5^<3I~EOm%KfpIE|W7T}9'
    'x%JS?5I?^vO6hy@IKO16jff}K!jjp>JR`Ce@`WkJc&nHBsFc9OE+=1WB_*bIQT3j1i^@k`v1@2w@)o{EZxfL>OQ<%*Ag+bhAUA^6'
    'vRn86(MyH8>=J_;Ub;l$4o3Xv!J5~48l)(Wf6HG^rJ=OE>peAg29(Ul&y6j@^7=SbFu&z8M^4Tc`K$f$?Ah=*eQ;Q;CL;IqAP5OV'
    '$%`7+1}NEt4#lljQL?8Rz)Wr!G}2Pq&{cO~=>;$tb9j40J`=q?-k?dsQ&<c_V<Dez2QFQhO-Ut1vcu!BIyB&)y`AkN4lW$rj-VaY'
    '_FxzY#EA%mk-<<N180bs&5%y9?R>enbFF*rnsDjINyNaG!$s;9Grd<Y^}P_i>aQXYuWsBz5A`)k>4LytY^0zJ1$|_q+ttn<t@#(p'
    'jU;aOJbQGUa<gRcnk0Cd%0CJZbW05g*kx8J8zDL!|BqA_zNWEmlrH$}QIUTcUUS}GFdLTWkaR{SEI)g+ATI}|hB1NgDbA{l$8G5C'
    'KRyo=;bL(P{(}-1Pji~*vq$p|-S~^Q2_DPm^W#tyQwg8O4ArVKjQy*WB_93pgg=nxNlHHtdZUPMA;}+IG>^H3#Xap$FZuN<P%AwT'
    'QXO}PL6J}4z2!i_mbV-r2W1L#`Mf=LNFkSMh{<R0BK@q@gP@fXnJPk9`SNLP#ak|Eg~GAvd>T}+N-2DFI<L+7<&&>J(plc<e!uBF'
    '(t+<Az1=IX7hjKlC!+N<Uh#2YyiD<7W0!`d9oK|bJ2ejTG!LA3oRupnZvgXzLNT6i^NE~jaT1(MVI(0fp*hl%P&!msKscn_Oc{p6'
    'JuZ<h6VjPHui0Zy3`nl&JTYdi>LP#RdC)brdB>^_nG6noD&jw+1hw5VJ%Gd(sglkfJ*kqSMV}(e<fQ%(70^UHm62iIMR^jJwLWZt'
    'XGHXqzOWWxYI#B}V;Pr#%B4%{CAY!%C~%*{lGG2+U@2N(5e_qsRR40KkgnfZYEQ@vWY@@D2$iaK0aP{Ka)Smg<klX04F1Xa)g$^k'
    'c!AdX=c^_D#xOxQ#Lz(p-th~b%?>I?8&<~+5<m8s_IR36;+_dKTl$v)-Ae#NDA=u&{*3L?57eK$#~wQpJ<tU?1_t!4)NZYK5+1R?'
    'U`GC9EM=yWYUCsBShZ1WH<v-Vc$u>$I*fzqOMiFEUaqwE;%a9{)8NBOv~+>aFV?N6)}ODY5|h<x!jPkthE|s;S+$x(f&mp161qy2'
    ';0U68>CzEy9DY#QG)pC(R6;hCG`h;lEgndOVJyc$-XAIF?%AWn_u@_fnR}MGhfufPF`tRfI5d*6%B*8rwWZ?8J#FP|>8HyOAH|bc'
    'V*Ex*TWf@@Zsj5|#$uZ`pmTMvvDjY97I-of8U04XYyI?<7k*xPof1KcxR?biA*76gDYq6L=}`N}3mYOmfGB#R44<f-GgRPQ&TDL('
    '7%MMeKJCq&#IZ30FkUB`N!3rIfi7FM*GbZ~B?X}ptdBhwf>7jt1qFnx<vO%Fmb9<)+D92gUF8BbiZDgNdLc*N1JH}A>7;smpe-6C'
    'x%B6JIVkLpkb@B$jYm3(1b{V+gZgO=!^97uYN=7{UrA5GL{*J+5dgy)W7Y8uXAIOJ!gWK2wQ#i7fBY3bs1AxAA1`pf(uzAc*M!Xj'
    '92_E23%<^a3yypzB8D}?MfBpfO5hq3r91zV{s@y^ic}_V;tW<xS_01*%bLw&#wuoTnqQTFOkRsmwvXRX!`AnFhA||H)PjkC)J8)*'
    'Qu-@%hQ`J~9TPkF7?|h8eylMNi@PTEBMKt(-}y?BF!^M?Mn7>nl)sQOoPua6AH!Rekxce3%0a)$YsFhvWVI+y=6l;}y|Bd?cQ>MB'
    '5+M_{fn5#A2;x$-6IU3_-0huVYpTBZ4p@7lCFQ}F9!{UE6ncJ%2|q<fU3!+PQ}+%q@#XHFUkmcvSFcFEmdiJ<+v&u$_^|5==yTQh'
    '+H!>6gBJ5-tL3ie{E+^p=q)T4(ElUyw<!&jR!D=qw{vA=X(m<+LkpF5fb6R1tE1YE83aO)Af=zQf88WFDPI<Kqd~L+4<#N^C|gaf'
    'l@{<LkPS*)y2Q(W{+wLWq!B^j7&YDsh}`67nDFOHgzbDp^W~rl>NtJmx7g+9(YXLtYl@EM|CDzABt#exs$-6<l)rtoRVyoEI!B?2'
    'Klj6S&aGkr83`vB>Y<S2DVT=<iVq0tfP{y{hNTPc0UEu^9`yjY>B$=&0F0K);Q^5uok+|mEPaqyq>w-pOJ%}{KB#GG=^k-yCN6ty'
    'j?{&U;P4B|7m&lRFjLQ%FIbOe5}*kWmaV3D;>>j0cpYLpT*wQ^5za!t<Lv&p-s!0$XtALyWCZTwT(_e5hFq72h|mNziB=U;MT&_?'
    '>pSW!X<IfPOvM;gFgi}$wJ^XBVIeA<F8%p2cDQ#0wj2rCs54G3t<uw_v$%FVP;q-dPB+Lu3d0ZM6hoPdu%ubR>%W#T$x;9`rH+FC'
    'hG=91vErs%c$FaTIPg_jalebP{}<^{Zl%Inl)0OHk~AUm(X%&I-&-C_sPIG~pHCO_hL1cp{M!9=X+wk5_Fc{%rHkuW8SD?rx)W;v'
    'xV@e2VZhA$?Gj*#0z&CQ9LI2@M^^<0w_sdzXEp$z0N|s;a5OKhO7qrCj?WP!;5eq^hJ$m^Huz>M6IC$c6Pnt<8@bF|yM#rJ_M46e'
    'mVABqxbg`*vuSOwM05YAhXd2jqa_Ti$;3dT{m-wC!g|pex<d`7dG}8OUUJho;<ypm*t)nU0jvtvD3NRTq;fPGhs4evE$VwfX3ex7'
    '!NC_QzM@^EIIoEumP{a*NZv$c;f>Le3oBl0os+c(ttabs=t_<*5{#lW%B6*}wovdj6g02+M#oH9#rWX8gC%Uk;*LJ8h>HZHrkbUN'
    'W>Qn?07;X#9Apc;FmS7p1=vZl096D8o2-{EX%Dop9MP>*ZKElAsqGoaCT-gQT{lwglHW{VT8#vFx@M=t!uKW|eYKPBj)D6YMs2x('
    'CZZq~d-J&ayj_aVdZ|+QI5@cFz&s}pP2+wp^RvNef&<2$Fb_b|jv-DEH0x+DvlQ*O&GV-^&^2g0NenDqN5&?j*x?j@4ZV2e;t;Di'
    'z||Vacy+fKf`PB?zoy_zR$-GKgB2k!=_!g!om=e1ltlc`e6*W-2F%)&@rWLg<H~&^0A;50Lg7)pht}t#O(gd5U<{Nre`S9&g(-oU'
    'h~op5@Yz)uu%A=dzt^JG8Y$6qSLn144ov5)PO*7|vb+%?pz-Ywr`H?pB`@^Dler2WF{(oyK08<m78?}la5CqXB{OY|f(}n&4WHPU'
    'brN|Y#swRqLB**FO|JT(U-s*Md!6$_$YwPfBsDgqBYa$Jg)##q6PCLb336TF^_5n!8j<vQ?6HFhsu-yMLQ!QS(tp1gfX81ZG-8^b'
    'lJQu$e0&wJZ31(EF0@kOMe||iGxPxUp{LpgTqIJW#VAt$h4br71nAs6a_*WYV)`o_+T~xSvay!)MyaYY4%xMv0T}}S@mJKc*K+5B'
    'g8>_8Q4RsaH;1Kd2ludx#D?i+)~#|T{8U8#<AwAg%nR-Itpu%)f{SxLtYj-yFHDj56ZhS=-WC@nb+3I%duY+cUEG~yj@mGs^A#BW'
    'pR+v>3-pwBf@&HHh|LfEGaesFNsp|I)+^uvGq8(I!vc4*-+CjOiALN~bc0<dhWruZ@v!U^R|ZYEhh;DW2n>yRVc;iXhvW!vbdJV~'
    'FbF1U=1|3^y>yB9ljCMY<tnb5HnCX{naupC&BT^YJW6xg1$mL=@~fq!KFsU<N8$A*_i68Swxib~9>1hN$Sv}VrG<+}Xjg#MON;Hz'
    'AQ_WB3B6G_^Bt@|5~p~N<d;~Vv>yFP{fS)(IBK7gWRvO;z1PK8BHpx;YlZag3-nEX+preI=t92EVE>JIi{5Z2sBzid{J~&{l~z!%'
    'gKixB63w1Y*;{f~eTt0@mxBP0w`R&{nioatM-iR65eu`@`o<%|R4fg40m-~$X^y9i%nY~HQk!Ko8f#($4uuUvE~$(7ga+aCU4rK0'
    'HPt<QM&%gW_ph!l;*$XSEJP6mQBK9rX>nngGHM8^IEPqz9*Y{A`7DHiV9K17v=RX|ZmT*pN*fC?r@iPddoq(5r_a=O7LmC9VU<<L'
    '8kRG_@j&tW185CWR}e^0b=^*8i9o`D=}i65gQc-bTI&J!YbZ6aP>dRY1HF%FpRqQvnBJy1|2DK)QO;;tCDBx0hv}~|bVNlRBUn6#'
    '#_eA;@DPV20T1|~v)_sG!n5M=C5EgyT!PzAS&g8l_eIRp4|L-?>4YKkE}E#G4@N-te2|207B8;huhy{1GoMM#pAU2dToQBPP#i=#'
    'bM*X%pA{bj51%=M@i!m8t4<hx^hZ8`i2NKjJ@-6Pr;$FFkp<<wiirgU8Aa*e-d49QQtlS50!r`GSPMg2XtJC;rzA$|3|)1SsWr}}'
    '%}9sxDAT=cbefVA!#kbg1b#kpa@87&UOMf|=_u5}abiOws_3KBqRqXbgTuwlvB5-GPPk0TD`f$BrKfvd?iwDa*zOoATwZJ(qDa<1'
    'V(D}w<58<Z`78oiViH^>IeeUOdVGPCi_2>wiBIT^j@q=P1cXPWe;mwqaSg3;d_WV9k-7BuQH5-sM4?G{gDR(jc13C-W84j^u6;H9'
    '3dHotR?7HG$$M6nrwuc2HXQanfeEO^3pw3;S1IMr4(`>e>ooDQ(#@}(-p#vo$Xf)KU(;^X<!Cl$BV58a_~f(RYUJKiYdXvhP!{kk'
    '<7u<(FYp5v=dR3C!Cc*i6+)+hc;7<mM1+dquhJ!7B^wb?9)3w*bX=%xiED89(Q0X7mD?;Ct)?$sN-RcW-40*%+e;}N9C_Rf27$__'
    '8C$KP`2;HQ2vSkO7RUycM^v5#h{oNJU4AvetK?VlK(i?dVrrB*uLZ{nF5)rLu+aGkce~fT@_D~Kuvj`eEdip$a_d<9r*qzodw4r*'
    'f6jBBUTOu)p1e)q#x5PfrNj6ljVTE*ZL?lb=kzIgNIi!4rAy*VpMD{r0iJ3leYH_TPCpfQaF<#pRP7O#0}vFX$>GUpyJAVNnoi=9'
    '4I5y57U^Go+ywBKnFT`OX3`5RyBD8CiPvz^<r<bI7=FTd(poDoIF4dZwQD@Adyd6{2($NsWj#Y-U-D36_j3F(Jd-~M|I5+oMmmn7'
    't$xAzl67*GDyM;T)_c+^=KHW`aQ@`$(4k*Dy?=g>c@9sPKGGpz8)uIK*J3|edMhVU?)Bp9GJHhD$eY(@5MNX57ga1e5+Wa0NMMFm'
    'D`*il`phA1zEGIW7h6Ttd%YahL`67-F|Rjv_ushd?0tU~W1A!ImN8}0V9L&m1M@l-By3XY=;ZxyRP-Y-w_@Q{8`|>6@%P<3SGynG'
    'jvx11TB+6QUdmNx4bS9qIrm&H#94=vghORqn77NRbT&6-96nxY_!m~}+B7M>HoQG&*z5#D+!L7+N6a&z32CAgtbY%*0g06a4`nR1'
    'KvYjh=kq7^6Pgmh8QBb=#jwwbH9**wGFwMT=NdU5BY7dW_rALe1arE7-oZNydbclkf7le-k)De2cK6S3;|O%GU*+S8l;)7qlU%`+'
    'rr%<YA&{##DTJSI#}=s$_doe{_x;a|%9vje^MQQwYf2=z+kJCO%PL6ITPrQo?}^sldP8PT{PVwI>|i|io?V|4+o>EWD&q_=8gke@'
    'J#`&s>He<w-d$8$x_`W?#Ek}zv%+C|lq;Ki-|e9KD0_T&xA)0Cc#)9xP4B*6qt3i}w|ny{1wFpG3$g+0;nMZy_ktu*9yJ?<%1T?M'
    'BLh+SH4PGHIm6RqMDe70xY0-n)4rgdQ!DXYU$=(<@v(6$UDnp%I+)0c63S=<>fQVUUX{W5uLjn}gi)LUkjCx)Wg&);-+1N5?4d}z'
    'D2tQ@LeCC`pi}~;-p#jVyk3;)X&^Q#?NO2AL2qvLZf%;uh_~>5+Amd3Bc?NDRI&kb_8Y^qd|rh+r7&MiW=)eE7fKy|m*Lwwin#b>'
    'WWcRVAA^CoBG(3HhB>{232LIO8W??nS9z4w1+=VPUBJ{j0H^f2xT3+l9}eaQZE0LSiAPuHWZjxPPR9pzF60=i(ppZYm6CDy!r-sh'
    '#g<GceUNpx{es&hfu|~^1vI`YAS{_ORko7RprwsddPeWWb?u{eF@EvgM?3OXmgH{7o8?P(`?NUZHkfxm*2#N5Fvy!s5aIzQ=dvWF'
    'Cyyp4A}45a>5_UYuIU|sv&_u3nQ(ng5{Y!w<5(!?+uw6s)D6CRjEomn+@@D0hoheE<cZ@a|IbG{8>#fAGiT49I}87b+$ZqgBag{2'
    '1hK%1oLQ0kOF=?4;gq-d?8RnEv;;7Gs1AQ#<NqWqjR=&Mi&AQRbXy$8i5Mm#Jf>^>V%H{v#O9&1PINbMKR%&^VHDU;Im0NFU*XMJ'
    'QVr?B#2N|F^MQ@%`2Y~rWDZ9dB%mE#dEAfNR0^|Ere&l~ok9AYdr&$@3f+ZR#J3cQ;x?iS8M?AbTM<^>dSsBK_^S}|XQX(~7?Lof'
    '&AyC2sOKWT)rA~VPg&iJTrLvpIZQ~4-H4jLh^7%>lfHB*dWm&lnD~onL3?~tBzKGzQ*)I*V`OyXhmfB*t(wf4N=YJJ(H%;28kLaw'
    'gt3guEi8X(<v498=fR`|p8P{Ap`}%%ESg%DMePYINDEA@c>!jQGW&Z5DFeK7>5}}V>Gh&YoXBi&UQ94Tk?;xU1wya3QpaG0)CG-a'
    'C|w*=+_D8k?qZ?3_c+(;SD>L@zv6VSk&^c~XKH_(u3p%^+`aW>bUP&K=VX}?&6JIxPWN=*{S(?|c%9Lw*D_LVrfXq$X=S03rZpi`'
    'A_#qK7d5`94Pi>4bxjGFck$0+5L6uytQop_=Z$Uo9&?++YhiQmf3S_$09@bI!0EPz%50rvbr`9>d+-T=UB9ZbxM}`nlPC{jjhK*>'
    '9U_xP(;YiBBG$28WvIy1)F9A4!CQT(127`JPrg$bvUPF@OQml<Xdq@z3Vm&{x*T<0vxIKl)?65(0b$4hX4{*zSp4(bs4lAv%X?q%'
    'pzdrZULL>@!o=x*^Y7A%`es|8hsjs}bYH#}Hqa(!RZbW>01eLu!P)TH`}Vse%gHi<EUc9MbB|P)Pj|V+cdnrk#2xPb8H|QM|GUf~'
    '*2g%q;P$nQq6D*VY(`VgAs5co-aEgMHV@lPv@%<uN3obF$8VIzR@qK8vm%I2_k(MaAO1jYR?J!~>?G~zIHy_C%quj1Z(Wfi#uM_J'
    't?uvdJ8XDa_EuzKArJoPZtwm!1CD%RBwtDXMG~0&3NSP%(ISOYXfTvSnLKgHY^-g;u&WNJ^1dSuI;!0m5z|`g$Y5Abw21+&^lKxd'
    'ogJ25dfQL`vZ$-ag7D>Ou)Ls4YEWSOG1>Afu&@iY#36N|NH-r+yv4alJE5o%<;IuIs1xJr7@U5o3^@d0{=CTp^VS>cQZUn_uJ889'
    'lqM^Uc1ax9AASN^9rB8>6bWR5psxICq;Ey8GipOCdm$`gaq99~X~8hOWq;3T(f5Xn@ClnD=fF<qeL6cDy41N4X6V!`W@xPhEf4<U'
    '5!|948@(|&zUW{F!XMgk@P~I8d{9WZb=KMbz7d}ar(oh7ZW^@zH)ekn7ynzZJ|a4Z?KzNt2+NP27~r9#1$Y=q0Ul0DfPQBlV$&r0'
    'mXw~&%pE{;Wl*+?crHM!$0rFw?IZyn(cmNi3ne3cRn2dJHu3@nA#t_>o69dy`7@&SxlFU=)%=SkEIf#KT<rMSqc3=EH{mp^$~+`<'
    '4Jn*>H*8P}ju8Yda&E#|0=~!X?9t<4j+k3N-8qWb>~jiO(soSi1|7?ePNZ&(LMu7=2tNvlk&cg%$Q@lSY=WqX_naD64=nZE(om>u'
    '|2_$2DY6Ux#zQW7(DZC(0|zS^_TV@m)G7ahNvOW-etVg;S~~4a34Ay^1*`rl9B72*UlgaUhvrsD$Vs3aN4jgW!t2!V5K}H^#9)bc'
    '0(S*Iic8}c8UMkf(zvNuU|P!Ob1*raCES`wxn%^JhM38|E&N+JQ8NOwa@4W@fo#M;Mt~SsNt@}eWR5~u@B8=9=X=i6^Yp{$qJCdG'
    'bd(ENH=vV55C)QY^|>hTS4)al#GUH851HsNQV1}Wv;za9%g$wiM2W>4_A=_13l1I*MxNA-41bN0p8bx-SFV+CLh-z}&UXW4JdREA'
    'FsnaF=Vv)fb6Rx}kP;^zHOC=ZZ=;Y2%f*Pa?xAlDx=&wO@&eTs{l+Un6Ur1Q6E=Uf!%{x{gCo*?g8`_{=ulCWKJLho3pustratQg'
    'ma+C)xl5OHS*N9j(aP}YVtKF%bCyw@Aepkqk89_04=dO~NJe*HJ}!m);|tVpn8AiG5uk{RB?TizDvQcgw86pi*8D_-(<7}vadDcU'
    'arMh)G*}bEqp+>`qF$Jy%khRR;iNY`#mDsYr5l+i|ELyEPnj-SKrP9?2~@Ido7m(NTb-UBK4PnA8B4K}R?CHcd=;f=0?vt|QqGrR'
    'yA9mDq;zmT9dWM&0i-XaFXZ$~N}?o+vUNij&EV&>6;{VLJXlwoFnaOk#4e7}rn)6TyR<@NiPJ7)V2FK37tuTL48gdrU*GNh?kYuh'
    'kqYt66{q_f^dfFz41gKD1rzGe#^j;X`;R^5)gx9<>koqO*Z9J0b!Mhd7O(y~evBtM^^`ngWizKaKFK3VM33`va$y<GbO27a)Ignu'
    ')m!Ga3+g%#@z=ONB*qdHgsI)@K`^w`9wKv#wjoB<(&lH1&(<IU0M$up7aX6Dt{Q;{<7g}|$?81ph6n-g$a_Gza=$A<)U>e@;2fXV'
    '@Q5XT(&m&te`LYvjVj1Ap}ULD@W!CH^u>5p;(WaFN|$1OL!DnV$}zSP@FX<M3Tx5C6_y4`B|P#X2m55Ce+j2EU4;B=c3q1vmvI?m'
    'uWxj)hj%ECbJ|Pk02dr4W_aoK<az%{CqiU{c89~J+mPkx_yZQA7Uf1aCC$~|{0yTcu$s6hdSGUyfzm0$cLWforIg?&V>K!xRbpi}'
    'kaNsPmYW`-xlt{nexfKr+70w&n9`^LttU7`Ms{}`F=Uc%l`1#jm-l<OF3UuW6i0WZdv~|{r@MoEf6{Srd_Gw>=$8Z1?A?VGza2SU'
    '9-5m+pJ^j!8c#krl*|*#EvE&7Yq_ZL;`S&FKJHt6dt02Km)EwRXfEKk);GJB*GD>KZ-3y(De6@>qQMcSz6!P`8()AUf&7RR-jo#$'
    '<OFWXayB%hrK|!D<s=mSB6+YlvMn?>7EbVl(!WFon<MQ5dA~uFC>g58lP=@ovlC+sF$uB_(PIXA{E-gQe&cb1swdh!AV|)k^f;$('
    'B52)PSN7k(8<|ECsF9`Ga0jb?(rh&MY4VJ*9hF1oOdnO{p>a7K58$EE1l&oPEtQur+FHb{`pk#X9MIVfvn6KB!A0b^*n7W%W-+$*'
    '1`i4rS?GPY-TUXa9cKI}W54A8m`62AU(PUCkJTnm_lsLH13zb;6rf@b&5cJN+Kfr!Z@FnJH1Piq@%O;HU1Dk1y#p-{CXXxd59mUV'
    'Z{i#{>Fhz%SRZENG69a3F#n+YR0r<jK~h*BbfYP$Ye}rshmQ=)aX1%Y$OClW_33PWVQTo+SfWElfk5qCI%XcsFQZ3U=&9?JV@|c1'
    '&CVavkCce^A@EKqKx2g|YY&Lh7|YKmO8Mc&zslF0>}ibogq%Sh8K<95rjJ)<1dq%xQXkMI6NMbUaija@T^R|N<eagtusGt78<39m'
    'h$DEQzr&|HABgK%4d+dg|0LR(jk{b#d~(b~qV9fEE){VFNk(RQ+)zm>^;<<`h*6aKt`yzj`${~h$ehz6vvqt*+to)5G?<}s8ZI3y'
    'oskg(+V#SGJ2D}mUsjA6^~BMYCc0UIm5}ZwHuKm1ogxPw!k+(+6@1V~H5d%0kJ~$+FXr>Zq$>e<n(tFe%I$m*FfVH(J7S9CgXK0J'
    'hJY?itX(quY>P1MWhBp*9{4vfFYz%oat<Sx1#3RaSYo+U<Q=1$-LGYx@0-UmHp>$iHMH%cIeF=lohDOT2ju0m@!Ye~B+Y8|Ln{;Q'
    'p;%BKOwsg6zy`2mKad-l@u_^jh#6fP3ZpOT>IiK0EQk2pOVmhn;%8tZxsBwiQrLz$l&0xE*{BY&bI*L~!zxa@_mrXqX~~&c%8BVf'
    '?d^MFdZrxK%7_#e^P|%$zPry`zJK3tpYPXgK2|im+jNj}e&k{9*XyCOGdXYw<nN<VG;*}cYj^^dp)bt9(M1Brd-+v)o>EKHt5p#z'
    'x|#PzlPbEvkdd0=TG!zsRB(!;Mzdc+d9^0WHe@E1K{WL^UrB6v)?kbxiUzDGc*mQ53@(0>F>!4%ql7GiD=P8=8S_NPk7&l)&^^%y'
    '8ci$WHUTTiHW88{vy79_ijg?>j2e-Qn38@q%B6*IB1W*1eo4ADE>M<kNVmsTG%M~;Pq_B)L5DkG8|n@HN_c1g^WStox*>0I)%OF1'
    'N^frq>N)oGtxP0ZY!B1eY_#qxus1dPY-q~CNZwma+EDDXcW7-M@{p(P7s(rkj$KUc8)_-&NAS)J8!mB2?;X185ND{FA4r;jDv;Yc'
    '`!U!|eyIJ|wn4QJ2RX^o(T;JyZwXt-7BD{%j6V#3aVbEeu$PX+zlXFx<N}%?n#3(U+82tNPr8pMS%Pv&kblV_(x3qF(kwSp&Ba@N'
    'UK1CVkG^UTv*xXuO8zD2|9q9^!At?=23!V8yNjMuWhoa`Ll1J5X1-<lMRR~&{RA{OZC0sDy#8Ifq`io)k?%x)tjMAieVdOk<NQqD'
    '{END%HM-V~ZXVNfcSrXcYL{-Dkgbp2;`{G7c;D)`@+xp=Z|CdYd$*1_@=92GD^9|~GN^i-mDUV<7oF}8Ut;F7KU^J*BGAP`Qpe_l'
    '_hq{VQgp<3=QBE4D;;WLS<{=b;aU5uM=YQ}Ttyj+eG<536=t$eZ+?kKYK@C}H%viu5Q%Txa129D*Gu2hm7`C0_P*JP5Edu>#g;F3'
    '9aC&28I^SSpTjx?1vXxPNNbb4TW%AN#Tq--4(BbP6P@NhSA2omIHX^wp9TH!ZSwzmZ&BZEkcW_{R_tgx2|ggLfkoGEjAF=A!2zM)'
    '{N3augGE#sY0XA{U`_sC94!(Z%OxbJrPme?Z*J}FT;`x@`YfBL@D<s*nYcDZh-R?(P`g@sNc-fpO$eD8-Scg^*8e_-#YWyy9I}Up'
    '=aThXGmEDE>HO`T52dvjUG*+E6%uYGjh{^h^!e%|+Ro9k)r-^CiOJ>@%$Zm^cNzM)kjLA1lHwqh*Cg?XDBU+kc}zN1)+-rGJ9K9k'
    'L0Fmeqw3lvruyY(5BKWSNC2&Rr9@IIOM?p~U+T?+Pn%tW8{)Z-Wys{v`;7<QC!2UzvVGkxjgWTptGJ0t9!TX_+XOGjLB|S5e8_c~'
    '2kgtk9NZZ1B(SkgB)pIqhc#hZvQw@a7V!Wy{N=1Q^7t(?5?SWrNtl}STSl>oeK$({;VM&}_w1Oj<=&h;-SJSb9Dewe?R&NGkSn_q'
    'wgwVG=^F*{F;UT@mo9}#PSxlTEsU2jYdJtoANi!YV5Dj0oYJ(F<fF1rKvm4DI>^2z?zGe+Plw*aY#&z~ZPfc+lckR9Mt5ZC6d0Kk'
    'k|HLe!?O`UD{^8a*nRIb8+M7A2BTlV!U512<pfl8Pmg)HaS+_+<w3_N0RiSf7_IWtSX7?AqC<YliK;w81TOwwGQJczVk;p!UkGfA'
    'l82+yqw~dfJIYyWwWHoYzyL7@LiW+xb@Fv1Lb0Z*apY#q;cKQMMAML5i!zU#sg8j$`V~4GL;~_#+r7{3b+27hk;xQYNN5!MqG6st'
    'icUM2h(zZb;wZ`VeS{K}0#iX5mTzwLKD(?TGdh7sjrxyFWt|nQ!M6_E#`ZU2XKp#!78#<!3MYAHNHxG6)TYdAKIvfI(DlF%1#{@~'
    'c`cTg@BioN?PPMhfvN38=0-ceoj7zDPjbgJjt>cm0c|+M@x_C#&-hn~CVRi@pzEw%|AEA_Ae1&ea&0jAQ_&qLOfup!buUN1Ibxqk'
    'i6)tt8i}jE%v8g1eSKzuc3w21rIO2rY}L={>0-ac)%2w;*-X?A+p$t(ZhR%5oKtH=Z0BsqW?A3!f05n#AbJ6c`2X^S#+1gPx#biN'
    '-URy5I{)`y-b7Z8WToRkO41>#AMm`~&=stYrFkG}G(4AsxQINK&Y_=pj&4Ubj_Mh9&&VSDNTTdEkJv>LNwKXdlGJeuT^?y$R}XBn'
    'Jw&@Sp}`S}Wzfgi{Tq0+<e|DzMmi~&Z29Ze<r#xS$CzeOj(D^ten1O{P#w}T1*&xttM5@Pl5T^}V_jCKsJPsMXkhP~oxN}G>xZ($'
    '0w<4UMLb9c6~!Sg^Mn>*7X8xE;PXw{MY{en0Zs8egk=|xK;5~yfAgx4s!2%E8OT`M13|J3-hc0M_fI<skZJS}1NY4@IfJ+6>5Ski'
    'uIU3=`_)tpP}(S5j8v8%gB~L-x7Plh-SecCite@$E7hH=-8ZeX3i9Y`zcX}9s1Xm+>0a~4iS&H*%_1fvBizZxvATY(S;zJCl?dT8'
    'y)YH?XJ6UJ>!R_Xg}MKJ#4ukfZu!JyC28t0kh*vrysADtacH{fo!*_z{ZD=^)6&NS5pvG{XIHdK%jEH3`zVXHZqQAJ%$eeLOkz;;'
    'o+Oiq9Zk>*McGh)!Mr;+KY~-<tCB#DpOX?=G>b4jfnI-zjX<zyAD}7ys`9MWL|Sh{m=-utvHOrymbt-_=+dQpdLci`$S0ykUk=pS'
    'R?L&CdpoVpjp;o%gOkLy(WL|Ko{V^Bv^ccP$V8Vm_pzYnjcO~6c*P?l)s$O!a<4FHz!vfkcsn#>a_IY^`)qIOTY4muN~7&`KHOWU'
    'v4DOOU0*@?Qs&6KlE=lP<xo1vqpMz$7iP+W;;7Y=7m-I)f*Y7p8~dMM#T*MN_d*oGD!%HlwG1n?VzpPoY}1D(a9vMio0C8j&~fP)'
    'eLJWIcx~L#g+av){f_EkB5-;Ml|{N1LMQ6TLSDFuX@=4n157HHZ3oTbY?Dsp4?tbxg_9D?qQslgHH%of##N52DB2%n7pxpJMPywL'
    'Q~GgkVrHOqG89LNBjJ(>ktE`Sorw?ccougy%Ob|%jOeas4IQ#{MnDG3#UgA#0^?%MAFa?9oz|H99uy>5QpbuJ?xlvOi2^I&h5JH>'
    'AQNuyR`D$VwYMT`+Jfv*bP4j|Le0%sW792X+<R>6cc|5<)C`HLOq1?aMeJ6ZfPlx%7_nWIQbMHrNiBs%EaZJGp#tqQ7W3MAi}CPJ'
    'jto5to*x2zz;e|;>JGo82qgU)7Af5VyjNOoW!;7b)EZ?kwe_6nd?FA@nUNqV5+ug{S;rI39)<N{D9BfZ?hpqTi{l>+AfDhz#t%*X'
    'a71nIRHO>U0mZdt-aFT|z9H~mkU@_>QWRy&T|?%2dWo)ioyTX%0s1@XA>}tbPw`R;IajqS&ebd1oI^NIyNy*BB}Qh+^B0%erSXZp'
    'X0ufK>UAJvGL`nlQUyOe&3D29ea4aSnQF5oZ+5N%q80CD|Dsnvh4+13x>V2%2hzbSn4}iqzKTzmF3sli^A(|<)4xvuICvuv<Ujnb'
    'eK8kS+`5;7Cv21@61=5o#8V&!Qu$0iLr_Eq<%un)1Lce_8<u3Yh9V+Lyk<!wCFi1`N`{}U>aK^Sm&(5aq|mt=^5|DxzrLR4D|BTB'
    'fb5KZHM(2JsQ&ek!n&&RlHEw?5ri|<b7RwakZ*W&K&!p%UX0Ek6!2<Wgr~?<3pi!#c=IBd>5VWOdM&>ObBsQMT6J0|V#j8^nexnp'
    '^5GsKjHK&UmVSkKKpY3+L|Y>ATb&2kH7*~{jOR0xdHoa}0ap37t5Irg?$E{3Wd6ASL@Gt}&(1=Jwf^Z?=~_$KZT+-_*L#I${BvVa'
    'HvL43hb}ukB?{U-_U7hXSEmKB(?v1l*@>wvLd`_2&x+rEBQ-IV5eVXnGp3=HolU1RSg}v5ip~a2tAaD8(wU3d35h~s(gZ?9MJGYD'
    'EdzP6bcErQtT~w{<kM+A_S0Z|OXiHu{H|Wn4381}12IK_k8J7ZWD-`TtlXxwbc0fC<u~RIR4<*OuQGFLmY=B2bD6qZ_F#gY0j~Y#'
    'UyxUETZ^qI+O)?z!zkq2+5esSLFD`*Q{n8<b9z7PL5n~hb7w1a?l_e{R-3NQ&X)PNH|OTvs;I?SMm)c2^Za^gVhVVEdOWjMl591V'
    'Pd~A0vVM$YeORnE=~cX0o3RTM`OJDoK%dEH#uMiS_YL?fv2veE(B@2jYI@R>Z3?L~VN0DDGxO*`bD07(aJ(>^Hs{5vR4t;Z$32+L'
    'X9_^HwX~?!kIju`G>OSA?rufpQFx8(vX)Jw1T`bm2-+pXrG`Z_7fVRB()1JzD`P#KSAu!?fL$btPfVv1>qyQ^sPhE2ZaBL7LP;F9'
    '$%J7uM&)(Wn0usy4dOn*>lr}cxRAJ373my+;y^Agt=RkG@immBnTu&ve<Nn5=<1IiLey^go?3auV=6irnx=&{b>@6#^&HH*RHp$3'
    'Yw?wTc=_4aUVQR}XHTCwf9}$y^Ws?PDl4}cK5V+m6K*4&hURz;Pq~?L8qZi#xvWrzhZqWNg}J$<FOU_ZbW%Qw`;}ggrTueTGVLEZ'
    'Djw-v%wcDg<H9c7ZgFrx>;sMq=*H3wL)=+JaMa(E7r9qs;u+1VVt(UMgrp@jq|gFUl!GhSagxscD)2E^6LhwibgKxf4<Z5S{)c!S'
    'U!wZZ$DX$J-cEuCR)oll!KRC4d4T)*ti>1$&n<;6371uR;J~Y-PP4;Y-U?%r2O<~5N&NX=IQBf|+L8nKoXLyK(rILZhs^@Q4>xS='
    '$%FCoGtZg63yi6#2W}NUFb|*)gza{Ht4rBNKf237LI=g?$sfyIa!4Zs#uF)HnF_kqVVD|egI;LvJmt28l_GdmudAstc+s)}D$@jw'
    'P&GTAfdXR!8|s|C_h7o$E4T<-JYP*@cg5;{jH{t_!L+{4vYNXG?*!IamsJUye;4{1JA#veao_z;rM?rq8<7wefM<s<RED5AQ#dDO'
    'jryq#DXl5NT3FIx%fZoK8H*nhdpMQtweg@t7t7{Jeb|L`S&dedv|3V(p%Eo{OGAwcARZqR<6gn;w+9~<l*w{ftaW3JuLB&iUYH98'
    ')rc<`^cofnzF*K>Fbq^^I5nK)aO$tb`Y_r+UZgbs8%~OUo)0$C2OLV#DScJYu))=Vd!?-ozPUEg_fbYOz8H)&hRM6`nr1E?hNZ+!'
    'Z_C<zsZn1aWO0I|YOTvaINPArrFk|6ByFt`ua06A$Ka;TzT@il)An+`^!kY-&%E?B&Rk~+o`FG5;9sZiLL;1Zi{5!|75^@KZP!7T'
    '2|d*LfAPw5*;y_@UmCopgCt^&1sfDQIqbM&w_lbW1&-hF+rC@RlC!Q<$mJPU+i%ysg{S;hdkNMH2OYr9FN2C(Ua7mSbtfxbNNRWD'
    '#28nBy2Od_<B3i=xR?$7fAm3nD+BL&Eesh0wV)hS*E?vmWNYrSPnW2_;MNyc8qQCG_L5&AQ@nfU0}RaB`}S7%<LmV1#h@KHr@_8)'
    'es&68JlO)oGm*VBPbP5j*yP+qd188=cPL>AZo1VfqA-zfUYy6E+eKQ(i^poU+I-z_cv*Ir6brejDZp;2z_<bCUU7U1DoIdI-kF9+'
    '(T+Pe<;_rqajimOCaQpyp$<Cn<`n_j?O?e`ZoQ!HSDj<ELbc+JODtu9*(MSy7p{~$qPf}Gnd#};yw=jVD1$<-Q}x4U-CZx@ZW!&L'
    'Wifee-EDhW0I;&$2#dgUp4(1MW(u`ddVbMu7V$bTg)HKfmjF8!p{8n6q6@`B40q8tJVmh*GEhl$>br^ae7WVh=d*qT^R5-$)xfXH'
    'R-LlyM;ZO_TFvo7MET0}ba{4WUfYA7Vp1qkItn=oGk~ZAv~Z?zkQF`Ly1&?<^m$>i;$e`lBoTgg@}qT!L~}=S)`ZP^<6gy^OCnsb'
    '>a}Y1V6DgjR0@>iTcnYo^Z7>&(Ci&e0F9tncxDac#wQPp+`Po7R`+!9=v6Qnh<zS9%3A5VSF_lS{Bd^ay0-|1LB}G#8HXSlWM*dC'
    'oyMt|s|7*3qZOLan3G=Ularn!?)E%S0-T$hEzeHsBVS;GicRZ|CL(Ym8I)11rBx6KpgLks<&6QT&H)9gqV2UMV8v)YA%2DF2xl=o'
    'bLKR|A+4;mK%FTzVYLPx*4su!!X~6CWq1yRUcDx!095~PO?T1jP>m-i)s&c8UdC_BUe$Lo?y}KFqk<&7#2JN(qbMaQ(*Pzp;xFSW'
    '<$|6;ej1cy8EqCPPAv!IEq`!pfSG!)&`80m%<EfmIuB$|$1p0eybvvR28zpZ5|>muLadKO$xDecHD!(ma|`?r19EwJJTWGhbVLpR'
    '>YAMjIH4;fM9^szW-7Muh~5-t`k%l5XcH}My7YviDV;H=cjI2~pEl!RtgL17SEsl0?;_Olaijj@Nx2(UbdU^MI<Zv181FZoe!2p5'
    'vtV})Ry9D`Rv|D->XA-603fNfiny|?;(!UN*zYj{Yxjn^yJZ`VdW?W(JoW>pUmw!_;ub>_egeGVV_1EA=OTi^o{SM-nBKPDl`R60'
    'pmLh3dOwU<SI3C$?=e^7?+t)<e85N`IpHIwp64`>5jctt;4t)Ioz(r(1VF0!8)J`jbp3z$pvg3odRDForw57yFdEl5bZLCyZ|{HY'
    'bl<$yyR(h<tjU9XgaUY5_+vI?C788WRN2k1DIwWk?{#l(?SCw54KWpC9Cko6G0E4Z?5Tc^tz`RORkOKfSQipD@*YAjbc63;9notZ'
    'v@iPJ<3kw=X>T5MEMz^q1A<#WzxBWFz3+7I{1$}@ozu8W!Ew4{CgNM+vC{eWs?)o9t@p?KdSyO|B5O&<h*s;jmmTv603VA;Vs%|p'
    'O_2ARrkUUpm%<|!G_Lu<`#?l(Gy$UKju;Fykx^K8wdI@^)T`aZrf;^L(mwZD5K+Mez<o`104fBG^v_&&==kWptC(2v^Br96KfNXv'
    '{qD7Gr~8{7D6qe|gNLf2Qt$TV-u8V|4EC>oW!@12y_L$#7&$LqH#}p0L&h2fO^;nhV8*{zuDgx%(FMmxpp1F6d;jW<-luQVa<}s('
    'a8>u(R_{}FHl+9FUBvI*d%YW5jw}ko14?}U72SaH;ca!0=gQUY@9!oY2sh6y0tPv?0YtcR+@}6|tp$2`DstS!OH}H3ieJ5tPMfPt'
    'WxH2^p8KDDO#2~rz-G7<tUU*#%9kR@T@XB-^L(Qg7%x?ns333M3&WuC0>~}D5>hm7s&hd~iDH7}kRcbvc*uuj$zq~gF7#k*t6@>o'
    'qiFjcWL>4@H`@t3akg<Z;~ZUVxyxWP94$IW|KH^BN_2NUNp_giUh<q*gI2xjWSyTd`p(aZ(h1(KVhb(JY__~e{t~yApU-B|y95@w'
    'Tdh?p@Q4TV;Bj`YFkXenFsQYu@I-YQ9)t5>`Ax#ZBs??%_%d6as7}Cx-+)gO6B8Q;a;k;vAy_Ec6+e@8o6WkH<rkT_vrY4%X=doE'
    '+e%@7(s5T>A##IpDZntD<V%BD<2E~yJvKX@*ZpbkN;|MUZiU?BRLfh|oo<t4J(+H{Twz=*RhT7D8+*-`CiH?9tm&9zZDwXhFHqpt'
    'V8S#rxwc!5ELLU9ql*t8ve>&K{-f|1XOG{sg3;;c_+!E$&C<5>Px=a=dKNGsG$PxTY|O}Op?NHHke2tRkl_0?9R!-Wnwz5$pciXA'
    'p3_r#4WkbBzF3%F_8Veg3lk>JIX=)qsEgm77;oWxNK4NHVkD5(Ig835V4UHG^I(HsN#KTajC_G^t7>~O4@9zY-HkaJu`PQ6u?bkA'
    '6MBWyI-TI2i4ULvI49t>F_l6`(39MHiX4<qwkUtdinFrfQl?$)4D6e19Gzqs5S%3sPZ6~pW8f!X;0a=%eqp!qRF9&!-=JyFKFQH&'
    'F{e`lL(NR*Rc=<F*}}<PZa3^nZPGJxiJ>zs?z$Y#eAaXj?ZaG0nE{hJFYw6KaYn>gOF){MN^+D}z|@D@L9?AqIMEmeaN(Z81o@e@'
    'F>~019D`e(E00gx&feLB%=H2fIHHF6?1!*(;>^UV!TEU2;Cy<6J~o2*$3~E5A8@n2p2<;ki7t?Jo*Wk_*2=mkcgAEIS&Gt{oS{^x'
    '$mi$u`J{79@*pKp(&9ROh4mXtuxPert9^;UUk6Zuu8=iXH(LOggL+l>cFWzLRln*5on{bH0;^)ntGg%<=i}X$tIO1MZhY!d>0Zyr'
    'oce<&&$03Gan&xU@1PfXQS-1|26Y(AdA|Yb8UWYOFg7g2Oa(};9Cmkds+un+d2y%4$%|{caIyc<dZbB@SzS1wYz0o)FkG*L)V6V@'
    'w$<|9cr{Yn+_}l>v<Hvn`iiGLDlINwo0Pg5M`xlc0*b9IDX<O6=~Rx!nRKc#RGXZ$M_&f>1XO)G&N_VKQ!0N^JK0FACASuBydJzM'
    'awBs>IC1k~24|Yv^4w1H>=0E@c#=YpQR8Ou+63`*ku0a|svr8eAO<UK8jy)-rV8SVFWI10Lv9l@0vG;FuIV<sdPdkU9YcJ{ku@71'
    'XO#++>m?U#sv>EV4sMP)f^vl!98u8by_P<vh=SY7E+QN}Y*`r3SG~my5Z{~h${Avf>Rj3y1*`F?ks2p;dI8ksLo}bzpqfk6ShUje'
    '3YRhT&kQYIiF7nNHbe*1_Ov#lHOGL;gS!#Q1%5X6PVDLHR&blDcx-xh(w%c*8n%6WtW9`TSp1YBHeQ{fNlG)CB{0`a!^;*}@3EIO'
    '+3lA!<@qJHgRhz}@5l9bV)AE{Stcj=^nvHM3T&8|C{N7AXS<x|iaRqS@kwC{`9wpRcxBG>(q@APQJTkvsYYlxON9uNNJ3ZY?s79#'
    '$W5S;k(pdw%M@}bvuy)%e9AB}1^N5T@QmAP`<1$P3{2h5K@c8o*8liIkBjF-=9>Sfy|-a*<2V*Y|H{aU4Zs9Je3AeukWaQ1Tjxl&'
    'k0{44p?H%8upl=C0T>^mXo^*`L;EV0axBM^O~;b0R20k3QR*nR>_|8EdsWH%C9eBXB|vra6K;RZ%+BmCK*~;X&#UWmViCJLA3Z%i'
    '-90@$-R7D}2G`R;^2`b=6N*41bT#$KmkWNEY|^1l*S#tM4Ew8IT)~pyC%Pgoe{Z@N=Tbh@oaTz#(WRWtL~^t?$?GKwv<Rqa!T`{2'
    'A8jw2TT#_a9cc#dCk9Ww_j}@sgeqeS=|jzDfSNYNNV||c+q5Dn@!2Mui9`X-uTR57yCNfwgL>6)#bR}})oREOhD}LKh=1vOFLTJF'
    'P|zbF0Tu8l6oW{ThYY!K>JdR1AK`7r4uG`b^{T5sK+|DH9vSay7>=BQO-U24fi~@cN27W(y2*~}CX3yC{mvJ7)bIn+7nS+!A$!P;'
    '>LEuxTzwOJP(xuXK4cI1Q9a}(s@@RCHw6c2>qf+Hl2Zn2i9@!^j*vA4<^^A6{JFHwlSm-QFTrRaZSww~KZ)n#v96HzR5M(M;8<>%'
    'lz4G<Qk!~p05|&Ho`-MRG%SFB3ID0L>hy%uT@&?I2jfq6+iumXdsX2z`B0RpV?HHLuKM-J16K5aC3Ho<D>kqZqk`CQMbmX_I+z#1'
    'LADP4h%Y+xhkC2?|6(?JXbRro+ZU-#f~~7x9ytSYq~Y@O6x0v4R>QNf7gt++{DqJ3-|*F2gAXo>c-sX&(M;&~P)>M&kRC1XHi(nW'
    '1^zguX{Q%z`_`9#{^Q`)JHuanBI3PO(5}ob9K4GrHd}q+I=#J{cRQ}#{s+GuzK*bCuxPVgD2Tv61mtehZkZ0M5pq1i2FSg2y8{di'
    'jevJVMRLQv``EO*xOQiF^}2|I#0(&Q(?E*oy3Phr3kdFhd#^5@X>C|t3~qli`1H!3|A>Lbes&f9UcZ6|<FJ#&OFL62=4hKb1&R+y'
    'GarU$Fi>@)M#}*JiRc#|EQ+<(E!qL`2(U7L!d-XQD{kii!X?n*<1;#4W4vO}5sb*Xdt>m)9bwEvQt;G96<``jiYMHv)9<?EphKwS'
    'yr(w?zk3ZMo2c@Hbo%t_EjkY~0^mxPV=$~e7!Yudti?^lB6@>0t02aDoqn~~N9b(+GQ9TX;P&p|&G!HRin8*-c|06`u)8z-;1<vs'
    'oiE=!k0;I7@HqI+gV#S-fdPl-uMT&v;t(+$;M>19eaFWm9$+LkGy$|URcpCj_ywXEFKocCiqmz)X}42>->Fn;!SW$dfI};irF8kb'
    '(P_V7Qeea5wG1_C#9fGb;mKu&0ForMR-jI>g-vdNyA!Z>;j!VZ(R}NwqUx-<cKt(B1~>qC#bs>Ao%JcNI|W3XAjH3YdwA_G9q9vc'
    'aYSJsO%;t0g(ig<ISa$x^JWOfQD|_{J#F6WDm3gh=$27Dz-&hjF?!1JQ1{yIEVZO2eela0cq(ktAQ9h{-vdt&{9^e2r3brL$h*y4'
    'A_4|HE1tqua4Pydnf>_%5mztaO?N?jeeGi6o3E!_N<7!8;eo4owvVi$E8>Xl^Sg=QN>b&TvK)$7l(0P}71EalNNQz$W74Y&3_eey'
    'C#5`+fE^5OUcvy1gDV%wSBQFyU=#Zg(G0d0!xBpUJnnNeC(md;oay#NocxG<-kkS;^;Y34kXUauF-|gMb&V`&>v7)S_zf2PU(}#i'
    '-=n>pu8@PJgHpX?G*|S0VRN(-8Q)$>*C=6)ChSyJ{q{0h<0pRaZMcoSK+O6$%n}lzQnR-?8Ng*OZTzIRVJtn*jch$6@<OYBaPi#W'
    '3;5p-t-166HvHfct~Q{}$=<4xLxV5g8@>xPc6nChDIHrLkKt$N=L{ALF^No4WRoJtVOh@)-@D7KXjZ_;;8U{(A5l3BSA?1wsG6a='
    'gIBI0Kp)*2zIRUCzjN;XXFKHMcP9Yg@E0F*>lp+LagHrSLU#X;cLl=pE{$_=^ZfAUxxvk!tFc3458eaLa+jCWtjIFN1acN&hJW*c'
    'hWEqi^aj*r`NTXA_9I$IfN};h=eR>6g^+_<`jmLa?F0+`Q@=^<0|!dQqIj9uN2uH2M(^pC=(VhUo`AhyV6P-MNaOZP=0+*Izl{>`'
    '%@@&0Q#hi#+UoSw?nuxnMMy&-<`)mJ;RLx8?Op-R5eY_W!VliMikb@wi<>v^e|k}e2EHQ(cV0u!%W?V%b#DL)pZUZ@bURh}zS`@x'
    'yR%bM8yg!bke$7L#hq-ns;$<V=ccNy^(j;)Yg4(Ge)!^(1+-%P3m}JFPoQ#8jCf6<vP)0uU$%__YEy<1axkyD4Yz}$!tKnFCk7r%'
    '&H?ORyV3##Pm;&eoB(yNv)S&swMjacnG-9UomRKnYQwj-M>^o7*PN6;=U~5AL2FtEcf1|9?shtEr`-ag*(4v`4wRd0bv!)C+5q)o'
    'vI?zr<r@WH9kaJo(c*-jjf65|#n_5lD2O$Y;H>!i+|@BCIy(YIU!S{1;X1E;C9=TTL?JW0bKaU@&=ei93L}f2K$^D=q{fBQ<-p82'
    'ofUFoQZ8_Sp9ZaT^f|-OwDZrw4-oLMRQZ4n*2WK8{gcq{p()4ENv(xCc4_41O>2N`Ha`5~GHo`9no;w}**1b!QlN^9|H2N0{xtF5'
    '&7^?M67hRbFJ=1PUDD>IkDz3Lqe6K<GzyPCd9=9L*eDgJ5AP3!#0h4_i_aLNHYWaQWjJwc6+a>v`tB>JHQv7qI~59FE@whsm(Z-<'
    'a4+1)1etplui*+BC!WIameE((ZvDx3szr{(Y>QA&Qc>Lh<JIB4_sI7VHh{2gy!?q6-u{1vS9bg)$={HnlU;2QBc@wswQtYRb3Q{4'
    'BmDmDtAp1r(SRgw*_qRiO0Vyu-2cOE7_r{m?4V2SaOV&HO%-wf_A8Y6_1)hi%CP>G^Bij&uRh2v^WgSnc5DTF-7q`$$=ANY9G*{f'
    '5mO^vIY|%mp~>g3G9aN<;Gr>?-?vB%SuIU5=tFf9T{+QjQdzLk86hwTwH=UE7TF+Ag#t=q-E$kYuG<UIJNrP-gPwH%?roTbOZPto'
    'n*Q|8gI8{$j`qe4x<xEYnQ9kCnwmdEM=umRfgJDM>Kdn?kR(6}?(g3{hfe9ZR^GpiR+7O-#Gp`5#Zs5Zc=C%cHA|9hS2_>VAsa79'
    'y+q5-E!c%#1T{hFy1VDTW%Ji|5m?x`qHZety7@6kqz|aS*WdP&$A7~vn8}dWH*5!Qen6TwaTinH3E{~Xz-p4manA?m?hHRVPlF(D'
    'ce&ztN#Y$DAOYlOI9uv&6i1S|g-+)H9LE|ST>2!+3>1;|fljT*a<nJ#A}uJXQAY%kE7EYf*Z$3Z0$aaz>A+rZb>f&<+AC+~yhG*u'
    'oHsEcGZl{sFvKf-!ZVX7^ja$`4L8mg0rBu4>0!b+nQwSp#40=}dWg0tU$Jx}hat8ajgu`5%^8g3<#wy_USdlId|3oFuDJp)$brkL'
    'y78%{#}3V(dSrQOC0RxH^HYyJMiILogB{BpopK-I=SGho=lOAk9%H8-iQ&^r{T4oNFI6#=joClu%8LY`*E-hPa63;r=zDK~^Pf(g'
    '+BkKp8$*aFSVgMaZg{=;6ug|6N~riBPqbPM*J<jg76NYwki$M-Vpu%#<jJGYJ-b+50z_?jHGpzs6(A-p93J?zWrH&!Byq9L;$mxg'
    'RYG*L*J;6v6RyMOhMb}a{?r7X19n|{TLC@AK2O02oO}fx`xRR+K_fr@@sGn+cqm6cbnyLXFD7?*jZKj$^j5KvR+}#YES-7;bvQyj'
    'sB!XdOa65zEh7Urt4pq;69p!>Cw74gm5vFBr6SwgA#)NaDOf&aP=jeqTCk6@@*6{tMs7Uokx3rW;MJ-N9P@f>y&D>m(+dpAMd6iH'
    'W3UFb>5s`bp@W`<_XJT!Q2IH`(0<|S@PoIIbN%}{e1;~ZS#;dsLe^h%j;I9MbVDO)1qLEV_6%MxvxY$*)ZBc0kCO9TyEwdnu~$$j'
    ';$x_&S#o-N&r<LZ%m5yAiF(I#aaLe^H*x^>45%?#LueT@K?ibC(6&PM$x&Fxt!$;^^xV;iKim_mu-P5GBz&k_BY@@-3T!&CVFC&)'
    'g^s&7;O1$QNglCvK{h$q`368GI!Ib19}OrM)N6NFZeHXW7agwL`clXFMgG4`z%g^9)EJt(WqoV4v_g+za!>jUO<pe&Evqt}E4xm0'
    '6*IB9Q7kUnriBOt0Ukg|uD43#&q*(;9Nw@q@WAgS9xT%#?W?{x&-*83^NCp3VQ9#BM&M+!L3q%hMu23pGEZ$L+p$5CMHEc7x$<`('
    '58k>2*c(qgQ5fm~MhU2FCJ0nEBY{Fwr2G*8N`BEm$p}t^3l~K;V;NG>Vt}6|H|+Kv7SzN2l|D#1hBXAL#F|255PAGvf|<oRWXrw}'
    '5R};8G(K1DwU8c}u+kyQN=sa!kzD==5?9)s$y^%o#8ap3-O-B+O%!^0<x=QKR1^9=udE*B$JFcU`9AYwQZmq#5m;evCnYe%D!oU`'
    '86bvFX@g6QTEG!DTdi8d?b6t4w%~CkdjZZwe;brcz?P$?w8QU0wzuG;#5|B4aTaTxGwK=BFnV2Eil{kM&~-v8OQd!r;ZcXA#*wst'
    '3T+*W`oQi1pu&*Cm_(%1Z7igso-+=KL48OgaZ?_R<9>+C(*SmFfX<Q(opVA{!%ueyAHu5i4>{?0BLaL2pAy-}`AO!*J}y7z0xL0^'
    'OXpZ?m7qU(^XGV!&-g_H**kXtvka<2EG*nlZu`4Ynv>{*$uRV_mMsk>$iX>bI<crHpiAwgx#_8}i{fdy>924bwybx2Xafu1?Q~k^'
    '!q2C~_dV%KsK4zkR{2<?=T)5ssQ8Knj9Tq45!fCG2UP-ROV(NlDMGA`z%Kf<yWs0YYRuu+ZrA(})Rcntl-fj;fHVvrfqYSIvdCDi'
    'N+yTe9y;Jd3@@5H$WPXLC}@0A1GVaX1I7boXzB7&usf8t9Zc1H<x4Sopr|%sUwASDBUXcLYzBtQJ3uAz<&zX;@+q*S%`%bdi9CtD'
    '{))8o@1>{ge`Yor#nQim{aqCEL@MGBq4&Cq`V!)<p%Q9jt1fP4A6)tP{-1WK91Z2|+r(3~ABjBVHGD>hzecdsho2zU*|JK7RgY4W'
    'RgYbJS8kP3`n{=}<<Q?JOVb5PZp8EuS31?i<OY7CWpdP1naksp^B^hQGi`v|ttEsXq#M<eGJQ|=I^KFbkrZTA?3S0zBnwX4>tSjX'
    ')da`SLAy&OzA*bwPP6ZHHqU+^Hf;2RMs@aZyW=(B_vTqtvCkqoo@H(E?4sN5kyG7SskWVcwso3cJmpsDM*`ZOT1lvkoeUMH-~wc8'
    '^Dm%HO#P>&!;?Q+o=WxHZZD2QN{GiE(@>{eP)#=D>#b&QwLFiXeY4SvXg1O*zo<wev8=*a=;7l2_(iX`8b9?2%zA?De?gGgXbrRH'
    '8;}t?>M+p2vY9W1Pq}>DGH`6RT1qd^Mf9Z&%3^qRXLxT{_hStVBf?syv~s!3o!PG$nr%JZa)%c++ow*|CSb;43Y)dFo!VJI7tWKX'
    'Fea-eg7C5>`qU#6vH*aV95)kwF$tZt5yqm<-B2sKa7~>*{P~X}HX-}xc*|t!PPW!4<3MX|A@=pv*F<bKCL`v=5))_%rBVrLG>lO*'
    'iHR6ni(@L{hs?o=5kB1V*7lq-CF+DC-SRwtUBYD7%jGQxxx;dj0CH=yl*T<t=P|Qs3bTR6<&`J<z*L&Oa@t(RD<>#6h#6ELPo~CX'
    '|CEPSoS+we8lmkqq=b_$r9Jsc$cf&mi0^HoDOo|Z;G38^2cu<-UwOI(J;tHRc7k#~A|ksfQi&+C7MtU(5cG3K%6A3SlIm_b+3l50'
    '1kNFPRyn9{TX#Tu6n4<&7~${+l_Wo{i`Vn>x?t^zK)O(Qv_^rIyot<qin5c_xk|b0D{Kqco!3jfl;FYRdG1eCR#&gbSDh149ncrN'
    '$ng4Sf}z&Mw~gTD*iJ;h@_>OGKJ^HtSeGeVgooj5I0vH|E<DSz3eli*Is^gUsyft7FC~dEv4txY>XggS7|Wsr)WNPqYYi&74K&!Q'
    'LR~7f<Spw$P0-Zmwz+9lR+l0!)6-?UZbO5iFcl!X?`=Wh0A)Q7e~GY?vF~l+-6MSr5M%2<{9g<(wH@;*54$y}jyv6!2P_(yQwBD-'
    '5qcBZ_AIJ{FMy+$qJ0W2ALz?JT)>=m_MFljVDNp7lCx(iP!i6IKMf0UIsn0#_jq=Lzy0Zeb%!%Ci%gEAaw{Y%IIW{VHZOz`N}`=!'
    'Abu#kKD;GFuC^M$T;Q9wGic3@&7!y@d|)x5Y8TIiYl;)VY!M7}dQ2-ehKtCnZO4{r+&Fv7W%PXE?9713pZEt<0g|M#F<<C+0WOU@'
    'VBBSV^VnmABK#SFFS$1A@dH#KYBKA1i%atSXInjaZUf>?9A<S)5Ic}-Rkj<<M&Q$XYi&#~AYf$hr32y0qpMxJsH#cm#=unR%>VVn'
    'U;f(XE~q{tp@C*F`1Fe5N+JVi`OYoAFG+}WZGI%l3Y00t>Vnh}<+uY{CYDGBCS=>^zxKlOv%VTMzy)J_`LwJ&iRCFoD*ckE@~?2A'
    'v=(|{M`2s}LoAXUW<sZT+pwI8h)JC2@RUA+M#C6!Rt*BY2bw2Bda|=AoE67w+E5}2l<YgCMYIfypGl11mm!QOF|3*biH4m%3)3fF'
    '3Of1lKnzNZJ%kq#-JM%>U9r9iIvF{kSdGV&Dmg|;(LOU~>Kz1SPHH^T7bPA%unvC4`9)q!k;}?y&JqECJD9rx2u@!>L)QT5yiQZD'
    'pH${O!<U`tGfJ=9!mfhqNq~zHBok#tPICkiJX-`chw$OFN>A^Q+9dtC_asYQ&PZjWs!Z9XDai+hrd2NCKba%hC-w=;Wbl`4V~<2j'
    'zFUzw*VyMC^`r-ro%NNlx$qPEHcNqpF(DY?hBI4Wat#9)^nHpx$?+#Jlenx8y9by~rvoBhY`VQrax1y2yo6p>Wp7UF<d!D`Ybzd_'
    '0}=r;39GmfbR$C-`YIGOG^#7f{kWTbXwbabfStuiB^g`l`vP|^S|?rToBHBxysrdugfvbhsMCoFBoIZBWnL2guw}Mvj7{8wNmyhT'
    'ovzwBQE{34EkOFCa3lHc)>z!{u_v?J_8-*dF9a{{1IL7I+%htRAitCYn@!81rLi`-8F8s4ua?AoM4QX#BoRnZ6zW{sBDiVB^8}@`'
    '+mswgevyocztF>+Uk|#RIQ7VnrBqyws4q+OcvUV3+u8Pa=w^Ql{4h%h+8!TL5(7%oPSfjcW-z2Ad>I>55|5Dnw`WmN9>|9oat|;5'
    'MaPjOqnnV?N5sKgrcf`rbNmhi42gr;d@h@xk*_Gai8xrRxOulO-&I!NO+8<qsaKd)JubF{5j#@&!6WB{j48t1%2;HAl9vf1f`jlQ'
    'Lb5>$qcI3003^G>HG8u{$2#FyCPr3D1}5dS+p0Ge<w*e7#b8q=40tVpUZ_wtBFjbmAR}8rC`SauQD}r8)45``nzu&5Sr+V`@)8(3'
    'UI&MoGa*>b0BU`#3I9vm_>kuya`c(vN;2ds9Gsx&lK2KAOo~hp6B!CZ$NfqTY|95u&z22pNj9R##If@9z`}D21UCXNW}pp0(a5M6'
    'huaV;u$(SQp<YB<hLSYEo@EmeV5Zjrs=$rGtl(VXsZue)#2AcBA`oNYsXpiyUAI1C0(>xA%1=+blFa<5DdEa{jM&dm0==UNDBOaN'
    '95oBkA!nk9C?A@dVsOUu{)|gVXbE#qMh2m3saAq@FN|`lS+NybqyA7ev0|)Jy`W@e%xw{%P0FG}v>BQALS$0edIu9<_yp{)Q?`XX'
    'Y>UD63MS!dq%qY4R|SGY28xPW)13>lF&~O<4}+ou9yPh-^7Ueok*98rZK)0@8n_%wV1?_#4bNEQ9JrCbW409dqDM@C=`Wfp{Q?{b'
    'l1jLnZUyw-v2$pwG76tGW|4x<25WP&+jgpiwN!dqt;tlk*Mi;VmM~*4!F(1A3<-Z$ShLny1`t=73opqUNFBxI(dceho6gVVWi@jI'
    'CCw#L>#o!ERBu+(n1`xX3M`vZT-v8U?O3}Ns%f)L86a`wDz+Mv@+%tS<^n5*0a2l&xCvkUJ<656rk)8(O%-C{BY4iiYNb|iGg0VJ'
    '%!S3Xj8dhvI+}vhZigHTB&>C5sxd}sPu2LLQ;bSc&_h?g3jV^&6lZezJX4w141cfW3%PVju9!}1z1{mJj48-QDDEzU#EnLg*-X7u'
    'ukMqt`}30BlMrQ(`=%VNXas|rCikGAzZ0=wU|`*^MWz(~ndge{w{DH*3%WaIuK56JeGcc3A{UKXe`U4$Jv4ALGEgcLvjb{vcU+3n'
    '9l@uZ`i#_;_hcp|OEfcW8<f;*wHg(tGfJWJLxl?s3K8QT%{u*>*Fpt7ibj=Y|8O)qidkl(AejzALR#5)y;Th<JZ8Tg%+u5Fj$tf{'
    '1r)L%Evg~F{AusH?%JdxM-%kCqDCq~r?sQN{%Ie0a(#1B?(k*>QO;z=?QOVjGeRTZH!rjoZU@8UEl00c4rVtwLehtIYzn}OJkE_A'
    'eO8U0H0*}s3qPBNigm~0bD<S^uvl@5Rd*bZ2-8+TlPIZ0V!&eVi&V`0FvRWIh69RSb=7Os{2?kK&1x2=KT(@NBd)oSi5o{~9ud3A'
    'P|)ESN*%{7^L91B>*axk+=T|(v_8@X(IA^liZ(@D#?ZQ9qhU(AF+xq%m8$h#;!l?5T_>;2n%7~g(5&F%Mj<F;QmFhuQ8$IZ6Y;T8'
    '&;wRGQ%gAHeQX6di7rn01Vn~PMNLNDoQ%B(t=jo6<nwnSpZ|Xz@;Mx&m5^xD7t*0h;8`kUre|#1haGj<+|sES%cWw@oleh%n+@)q'
    '?F!qR0z-A3nJyOU+nhAT&X2Oc=*_u&p<XKL=*^&^<&Eggpsg0_#qXjwe;2*^yXejTCr57{l`*%?5t8L8kK56qoaK4TrpThBCSJux'
    '^AcT57cate!;=xod7kcSJHB&1^Gm$3O#zXFQvo4l6p(QV7(VJ29-2-tLI^h>;X@e++w4>VVVhT58_zo{E(dL9*EoC@861s1Tw3gR'
    'V8**HM=&r$w1m4f`pQQ4l@0Vom^*HS!d^tA1o}EO1*7KSADEmJCyxB!=#dx2lh2)a_Q;7@aroGahkv*zesFa0=o80|h{;K;;b3Ox'
    'Kng}3ggZOWneNcdsfi&4W&Dzew2i0=%Gu}0$vT3A9|q}#u3PUn=)zss4tNA_brf*E$RCLNc8G=FJTwcuA8C>v#n<O9i^08}!R>Ry'
    'Yr7Hg;#56g-HlDV+VI+!!`r_|Qk0V4-W^l7(XXxrs{ZOuQapI)=kRw-y{;sP0JN{4!?cg@pG%7S_pT0aUQ<bX$27!u)9iNePQjh?'
    'NlaKdeE0WbYV$SzzyN-B?f&go2Cwd7KsCHwf8oYB1bB5fRDbZh*8q2~elezAwI7%%3ek6Gd}pf;G6S>L{Xg8@qly>o=iVM8YWEwB'
    'z_eVrhv_-T*4ps8tAUPQzc_sVQj($=UHfu;?Meghe+N-A_=4hd?OYXuS9ZoX&_jvGVMZ+&uJ1f}{qs>F4TI5*Ml4MgV~W@N$i*p-'
    'T*Av!hxsOuFiN=Q(j4bIB@THi#5Y~N;y4BioHjQ+W<R)hxJ3%Big8ytN4sn~7}|SuyBzX4*e*ugmQ6(m+aA*(hlq|CJG$<wM#CY('
    'N4L0Xw};pE9l?RSWpkS<dVyHQ90_AulR>(}&~1Pifrjg@+n`vr&@RR(kXXdm;Z}p8kD>iQd;$)mMsZJ*@`8AhLMp%?jvWhsG34ur'
    ';BWGph>Qe1D@NaSHDkR6VtDE7xFp|LB;u~c7mm*#e)<SVaF&9>kY99kXsZSIDx)Rb=*VBz7kP{bAAN;Esy|kQGLWkwJt8XEMK&C|'
    'O`=Q3w;^ST^8?`KOWs*WT9NnGEs>t`vt5`W$*2+OEn@~IBc0<BbN+p5JK9s^jYdNO5^D`zqVUC0)FnB$1<=V4f%;a(lQ6viW^29G'
    '!Gl()>PO9yZ9U`swBP*t+<RS300&@Pu+H7nE*?-O1%_!<0a4bSHJCFoN>jk>8Yv7(dCcumo2$-gEKh5Z78rGx#PE|{XR|Aw^4yhH'
    '%BTBw^so;D+aX`cq&V(+R5gj+aOM&Pc#>N`fP;tLJFX5gB6<=92e9X3ZqvajY~#(z4#E3uD=C_-1L7$Rjrm>=d%);C(V7i40+o<I'
    '0A(!TBZ7tNo?6rKeVXEFx3lgv0W_y6s1^9WyJ~?A9f}IZd4eeb`ij(ul0Mup_LMk+_xD;&B!m9SD);)_8ls>fF~8ve{ICV{8rI<V'
    'L^aZM6P=`?4$nU!RjjzZt~v8Ty^B{v6$nmXWLL2Q%Np?Ot>Ye|wb4K_9jR+!KmZ!U(Wdz47O>zX=F<p<3_!MIiVH#tL&sR*IidL='
    '9(=4{b?g~gZ^2UObg5~~v{6U1I=tFclv;5ro3u1+&93Xi8i>@iADjaDHu}x#DpRkVYus9`Xw;bTB@`x}1QG0G!YqN9P*@-k6gfIX'
    '^e~)miz+PmDALq<%xnnV5C9ZvJW>@+iNzL3D_$0nN+<NUe!%aCt~Wb)(7tKHY|v~K)4T4y=#Mfh)qIF}g)miEV^$nK0Ku(K+xyEO'
    'FsZl1;&JzkS8Wj*BXwCvRltByS_mS?@?6F(kE@CqB)h~7LE?02tK8j?Q`zmo)-olYZ?z8q({0v(**TaghVI#Jpjtxfqsb%*i>cWI'
    'R$yw%##nro3><@(cGCs%zR^M%-*H`d^^xXniW@!GudW`T=vP{4skJ;w0*s0$I?l^pgHVB8a!@usVp1Vhw@KVDyM8F6O?bC2{_%ZO'
    'QyQB|4$~sV29Z3@5sHru4<wW3%vHdaqWR;tbg{MqG)yM#Rgi5dH7l5nJ}@gNq;OKOzC`<~Kl!*t=-PV(iZo-uaT1$@|E+Iw%sO8('
    '9%VkEkrvuE7}HqqwAMihJB?9n`s}Qn^4a*hr+Rx9B=b@1UrL>nh!$&+*pEod;42rzN}GmmVVpa{Th4?UJ&pH2|2?HJ`SkY~|Le6K'
    'G5jyrA6%vo_(nkZ-+Vdz;58YyQeZwH*mPezCuT4(X{LZr{$~tYd*d8Nq{G<0Kf7jrJs|G?@$TT&>#)x{H+bz8*z?}IdjIoVgST%`'
    'WG1pbi2I-IJowcwI6m&(;rp+sh5?1TZ3+i)bq7Q0KDc=C!G+uO;@vy2DJI+xE?*wLd+GjX*C{MCCW}yEH}@oL22Ef9I=p1gF#<7E'
    '=_i+=<4}7D7LQU4zqkSbKDdJR3<mVd&H;_CI}|VUUA%q<Tm3uuV&?`?`{4R{v>sr~)Q3!PG5F{!vyUt1#o)~^0cHFH8s0fSxOGRG'
    'UKprdm@u3-#VdyIT_v_)z<%pbehgr<=irzIZ@z{tQ*dYsWy3Rxck2HA?%<<adbAvQ7<S&jx<j$Hc0V3mJjav3F~ElJ|IFx;hH{aE'
    'zA9R}fA1m!&Nc%KpZme3eeocfXNL&t%FgiK#~SfKO_o83;J*F70SD8$82;)qcF2*GfH;wAFfKkBf?#n7Brzn~kNz`J<c(j1=sb)&'
    'sDtY&h&v=A)h+?_@jV&1j<EHckB9f}4BxmBo+h42D5!WmR2zJJ7eDjLfzc!KkZxZ63|~BWe`id0=6k68tJ{bI9{BLx9iSgtO}1G}'
    '!MTt1b7^?tR&d=Q8t&h{L;U7EQ{06+_~OAUw+;NlhvD_R!(D6WH{Ke7O}{}JI*pHTY0OOoBB{UY{~5=H(a_(yqtI%!hy8r;TNS+N'
    '+Ad%WaFC*^AKrrYfM%5m4%f9@lxF8NEx<Y>z%*7MuaUv+E2^)156P(r$BNw%+*d9Retm6l;THT$4D#}qgP&b`@UwH+{QXZ&emeN%'
    '3I+xJ>T(dflB=rN@Ma6c&n~6xVGhopmve`aTQK_Q&7T7gkQDjg>Mo3M@R2Vd{`IW`7|Z3s&#n-|c=guc_9rq9&)^-34}bG5RhaQj'
    'jlQ}|mOZshI1>`XunXnRak#p3gSW2^KKzOn@r8T$?*+sMw2~Bqx8R@QYZpMhLJbR<@@p3~&xA?4g6#G8m&lrng!_lv@Jdn1;O<2<'
    'I)ii!F~_??#sAzDGFIiyiw|D;QiI2aQH1=LzW^$r@l#TP{qZ~K^WMk6Gi|v!ymMX&mixCUE!+LCUVZQZ(C3%91~4Q!&V1C;B9kjI'
    '2VlVrh1vEU$`7L{GHT9|>V(<O6?5vC9)@?`M*)GK4GZlR6OijyfQyRZ=U1V;p*VmRL306&e&^p2rHFa`S(<AJkWasQ@b2z|cg`yo'
    ';EOhtKR{g=n=K@`q5bPu`TZTtBsI7M?Cv@Xh%rKazbcxap_5!HO>0l!97`X3>eDP=g?oaET1Q(P1pB04CZ4eD$cw9>Y_eJ?j8Z<('
    'k<r5C6I%2Rzwp%2=fv~J4*&4T3AXEn2BjT30|`1XN;jEeNZ+QTHE9En%qnB~P}#<Ci6b@{Hk{3oh<F}8(oKAsqE+CFz##X+y5DBU'
    'rMt0qqp$x7GY{bVP`ftzB8SILqH1pG-J*KsbUbGg1IytkTMds)kUq?4jNIH;SK5En#$u=lIgnaqRCZQrob5O(9jCo|OqP3Iy$~5R'
    'VN3_Iv<9kU7tgz$DyN1>KN>1+XJWu4Lg>k0wk9KckdNu9N6as}hbM3~nP1kuCVWZ<UOH#sWx;+4)Y*o&8T+jY7ZPZJCkGJ$-xNjY'
    '9CdbCKPX6>&v6$4P^2EaP!&xYt{lh7md37K(nL_mK>ZX{;a$Dc!G$J+uag0m8?)03jH4RE^EPl4MSjNhR!0{iq~j^YUq8J3hWG)!'
    ';~*h+N`-GQr$z_+oYhR^tfo^V<~1{BUU?*u*bkvDG#7rQA7booSO)8@(`cRRwE8Qn{xO0;lbD_#G(tIiOy)Pha0n)lu5jAz#wME='
    'ddgbsPw;2~6v*N{`g8>ojiDWhGD2!*Ely%)#uvH^))|Q&=Se*vPn~{+&lYHSz!0pn3N#vPu%9tb8z{e)kt4JZ?XP!v<TbBecku$d'
    'VO=pm*<|Z6rgnCaSX;Fuo=yM&V#Qf^lVm7zn?G%Bnoclep90b0qLnzMu-6U`7NZ5oj?r}76<)6^S{uy}uqI5f64emU1w}M~9+F}O'
    'U?WqN+hwS#IA}DyvAY(%lNbqrWKAbZ=f!89J8@DRes=Likk0?|!qFco5j}pgIcCfc(Wd<ZUhM~|)a2u{F^6GlU>qrkt%UmOm!F9$'
    'Mb1Yq8EEmWv1bHT+K@p>adlWji_j`m)Aq?2<)z@0<S?-<*oi*XogNmo1a&49`H6w0Q)!vRf{eGR6lVdFZA9n6Q<uq<I9Jb^V6LRm'
    '3SsmpDLb)@^{Ef9@GN2P5oZ4(Bg}r=5$4ngrE=PhJp9o|9(#{F_YWC&?%R$#pAyQcq7gin*?W-rf5;&7-*%9N6s2Xrb5N3OT}jDw'
    '6ha3P)``d7<1YL|#$EWf<DS-&>q_>7^IUO(w_`v#p-&>r1BksxKm89G{q+7vKYADI@0}>HjP%Md;*=c@#3|d)HrU#bxjnN{3@LWl'
    '3Mm$mrm!t{3mn=ddYcuNu(tP$@7<Ce<K1GqwPe4gTMPN7YCm4vttI5LD&2lzU(&RdH5p|cRZb8gUR6uyfVVFSaH1zX3%31N0$I|m'
    'n2UG{*1}+z99d?A!99sR8Ic#;PM3nsaI7J7=hJUvXzB0c-CE0V0Rwy<{aw^3)vTJZ_}St91|Zh^nB|p;Z6Cl<RJqZ>?N{y2p+57p'
    '+Y?7?u48)dhP5xHRMp)L_C891W=?1S@b61HBWMo;i#OUhm#LAem46%0T*BcJ_BOChK71Ct3gTMEN~AU5!H_t~MSywvK4|Q5X2M|S'
    'X50@%t%n4tH5#7vO{sx@JBY|n@?k*2oDQR4!ocfo@8y@BZvzwgA9^)01=|h~zJ?#-{=ua5OQWD9|E3WTKKy1hhx#uPH*cX9<?g{+'
    'AC^SJ6{=uWdyVh&OLNg`Ubo?pL(Pxj|59d-$)kS8tr~kRgo?cAMpdi3jb6n29`)qFdc{o^x~gc$f=DqHSn|q@zzoR>Ps@G}POZjF'
    '8#kgjN!?WBPH`-*b4n!8c2FCkEM}y+52qnFj29$EET3M}fz;M!>gXvVC0dA<BIYMTpZSK$2=2aR$Hd9WDh@qr@%oLlk!q{GX}0<#'
    'Jb%NcYA}P1mQypEdrH3hrqDG&wYI>+7vl~7+M7g5$>%8kgyB!pQZJ+{Nz~#FC{9zphcMr2XRlgNZshp@{5rYnHP@8B;~tul1)~#{'
    'PED~Q_Uz#w9DVvQ1~)X5m#V8iO?j<a$JYcI+1XsATXL<=;YK4KqliVZgboIIMwI8p86(4J$3+WXJjOoDu>{907!|QIM$L%{(KNG^'
    '!W#7(m}5+jgQ@3K{)Ql7Yx{vHm??EjP{@UJ5_T`E&S?)L4aB<ZFfFSw4qQyB0AMPPJp1&qql?dgZ29NsP8>P>tT=h%@Ux4@g7Xq_'
    'PNf1UVZcXM#t<xz9*XHb9W!%BtnumAURBx7VAYiCXiUw};hV;o41@{f_Rp$+1|-ExLl(2%L74-74Guvpjb^%l_1%v>V8(#8O7Y5F'
    '5HaFuDi$Ls&t0TO{yHnahR*?G#!S*l-z==H6NjHZarpUXCZ9OGc;qRu`23M0Pd=j~e<CWikmv#^l#~gxwEl;1RA&cu>6gBTQ@Z7m'
    '{z#I?5$SpU@NVZJpYst8=j0-OKq$|0!>xR*Pr2<-ZhDiW7kP55=lI@k;~E)z_=YQ=@cp=go2I>#csRFj%jX*%zAbO>hj;ZJor71?'
    'z{9z3KZNhLi1gaFT((F0Yt!D`bkDA`DQW${!@6Rtkw&{*ldE;4hqdiqz3TP$@TUIzxl)r0b<lG<;5MD~eWt}oZ)x#2@RQc~{Kn4E'
    '(i0kwg${fxujfb`BYxhmhqLe59O=+(do%CXl^Kszmr0;eZWfM2?Yk3{DPSR`nD64*I^wG=C?>W49v68n@VeV}-RkPe)*8vqH1(i$'
    '4z}MMMjwl(I6hW9s1$}(IMd}JmaxSxOVgkDaDQ(rG?WRE*+vF|f$J?%sp5A3B&Y<2v=#PhfX>M{1>*{KVyPf)cCmnBM$~tPG#-L('
    'O2nhV5|bj6NQlQVG!j-$><3Ee-4R5S25CaX9@QF#o)*g|!c+p)aG#|skMaE?XircddQusXeb40H^S}-MM?gNW3FW`SI;}kmdn?7h'
    '2bR>PBUMy?C4+MM^=rQtw18u%j4H>hFnF+@oi*PP2Bfrm2AC<XZwaJV7jb$P2g+r0{U>Dfb%{GHN7coASwy2<wkRT*j(i_vI`}$*'
    'eT|-1Stp7YS)YPaB0r9t1jBVKL;^7oL+D>ni^*0rW+)wv489i}17VBGi~!cBkv<0Abx;nLK|kCOi!=?3n@u!Fd)*h*=ODc=Q6Dn%'
    'pKc_D(d-dyw>kO3Vl40xt#QcPQ^jK73%d&KgJEc&q9Dug+rnXi&H|0WYJferqKth|+c%#kNp(Ep?Fg7aeb_fd;_O**KvQx6zNmGD'
    '3{I`B(GXx3-*1YQhg?^GhlQXW^^V{;Y(#f$qD>Kw;(G9jFmpl*`9A1GGLuH!U`YpnDckMEaOcK$m4xOrPQ&f=;;}{8XW@1ZK}W3&'
    ')37+F9j}4O#rR6Ohk7HZa<F%dB}Oje;25e1c|)&OV`?TQIM<RfC6szZz6{QX&juprBS23<Zj!W!B814GukQbLG?K8;n0f3mT1bQv'
    '-DMEdZTzgM)4-s{>S+4^dk{KxAKPn$3?vLNayX+$i%Cq@BZnJU*J0xNyRB=@IU^TFXsw2*Fy!4WwV>$D$rus7kG?`4zJEi#Hv(Y#'
    'zLzMsi5{d!nC7Df1}NslX<OfB0?C;@re;i;AQ#cijcE_T<ESnxoMsz$z%`7l(sA)r#I5OkLr$%B<TSL)=Lvwp7`xo`>G&j;G=&!q'
    'dK`-x$5FQ#a{%XwBZr?l`s~x>aj7h$82hc=b8FJWMOj9d7)z%f`6=5srKtelps^D-82E*Kj+c{G6=lye>iB15Xyy&r{fu&KCRC-('
    '2Bfu2n-ceEF#;@UXfqmxXRjl|@0FnqZB)`499d2Q<@vU`5mh3<(WWt@LBn7cSw|UQ%-P6U5A3*RjZxWn`9l<942z6W6R3E^mv!Ij'
    'V*$@Es0U>?(X0g1j5!VOWtRy}=K7Wyuqgc$9o<t~c8+WLPA8FFN+l00#FnR4k|GuheLZ!mJ3*g>{>G^<L(I)~^<q%SID-yX+AJf;'
    'W)>%74!q3F!Jk8AF%5qwCN#^DYl)rO%AvukBhb-IhsxoZmnYdIS5Zt)^`P@WjM?X^GTfSOfb<lZ<V}Gsbc10@<pT0mjK!uLT1rVS'
    'qavNqJ?qepM)xgr4hg>ohIIFuTD)%CBU5|`S_!bEB@Z{G%K=PyU6pRtuaN4tK-y!vIbfWsTM4<&Pad2bES^XN(almucCin9sg$w%'
    'Mo<VnD(#-cjwP%{_p6hWri2~!iCy%`dC_pV{1y|qZKx?7UNwtGZou(|A1o4W!HSXp2ItiiNV2^ACgAs!n2trMKZY-*N?Wk^3Vn#B'
    'hj@tnEf(ImiHillM@~b`R1O~wz1)RTQC>W8^dyRYbU_H&)ugYWsob$+p_-)VlmB>(6Dp94qUoTxJS%-BePeJL2Sshh_O=olu23-}'
    '`6#OG?C+=!kHg{Mv^UdHvEej(bh%79M+JPN{1V2i)mGaTN7>;Foz2W|J#zN|VNYKxZnTS(e|SC4cWaE#mg%b%^wApUo3$rmO-Clc'
    'tKrC`=2^~qBxX~oRBXhk@Kbp2U^*|Eq=i&Eb{W}V5&`)#T(u%|%#3Nrat6{45M0l9T<|x7@{7HQ2w2!;Fq@K1G66X4HmIWP!mfw!'
    'bT^w-;p-Ttuhq9jg0TTQfb~^Q?|^xMo!(Fsa%@bBzBtZ|fOo@G6LhZLbWVFK4y<rsN?yCtayqpXX#yvqSJvF-tS&9&;5D-foe}~s'
    '0HGXH+pntAgAG!gY;!@N(FrYV3*l2#sf%!^aF%OWdei7scM_z+kcZlT)Jc#Q>P`aydf~*eR25`w&*dDl@GMnGv|2yWXjS4%GV|0H'
    'IljWO#OEnk(q3~;Wm4_;>XSwEdomAaxSs}cGGpZ2n;bmIL<uMsORaX?I+O*_=$*v)lk%3FOa-h<D}<u}THl;htYT74RPT(`D5x}f'
    '{pqbej=STYZmk*PhHfKNcgsm|kHgWZS@b3Fe%Xi5G4y!%U3H9HKKd-k<-^C0{s^S<2&0E3qvyt$4>*A_nZ#mAmA{xNb(EFRpu;gn'
    '*RszfRaN7aa>BDM5DTUWVyrRk;Vm&`-ws2@4OIOsm9*J!G?F1gRUkh^zGq7C?A7CD>j%ozenO^8mY+BUbJ;8?>jvRCd-j`%KGmIU'
    '?Z;I;EIO;RQaFcGHiwfopK6+Eo3og<`OpCX4B1I!(&n`mdNl`9H4}^Z=Bb(knVKW>G(QD{B(KjddfKY+K0muOynaOn!7}nT6JP7l'
    'rFhCz&|P(1^7{oI2JcpTy>@qYY6=q_bW<y>)(S9^Hk!*?>r>TkH@m<$Da!xUcOH|;$;#aghjSU|Oev3V8L6B7%+1>>hl<P$k#qCY'
    'xvWesROIAB0$NV?y-7M}cWcR0k5GmZae|-4@sr{SP{}Bj$#JK#(r=2VTOdNJ@W#kuVkRu96@cb+DifK=D?MlAe9ENLr&rB7=qm$g'
    '*ZE7_2FQ7|uJuG(lnRd~4_0cmQmG10+4Q4Hawly&bc;QkPURm>B*(OXS*o}Z$ElV|d1xe;wHwK0sgYnBm4nr3w}csc+<HA*%Zr&b'
    'LNZg!m1YtK_>)er=Tuj5+053xGj0vWj^5f^euk=I9@BnFTu|C-l^+Wy!p|b463|ipIZ9SGN!jXWWyZ2#IyyTW9cH4V<YTg<A|;i^'
    'jAPhCI8RHq)IO7(KE095L&-pj7S#r)K~)qqU8v*>bCgO=Csn~TOq5-wh67*CCfjP#XRz*ecim|;wgOpZQ|Y|Bu5-~8rwjQaRF>IK'
    '%p8r)7G(%D39MM0&gDyUM%p5cO-zGLnF#}VSVEa#C<)ATHebq3L%%Y?%$90Krm=xS$sC|3JB{cGB;_f(Ih8%fNJIr6s`X4T5lu1J'
    'J!0lyHRm|RY%<N+yD>+mIGE2B>iJC8(J5RwzmUqZ$zxVe0f=%n4Uw7uxn3z2gSo9JowTtc^N2GwdL$dl+9s#55Q#jeQkt15g>$l4'
    'dAzs$EZ)io-2GuZN9goh#N@}@DkY7T{3xHD$rcLMRNI-mxWG1Mw+UoTsui3H=O}hoU}j~6nOR`Q4nj8P0e;AtdX|5=bLd@JZvZ^f'
    '_1wr9D3@PEej$alEMbijsMBoki@D`Xk79CE;3{sZS|Qey&)BRf4@`P5{sxU?kiV6(6}L#KVFOHZI=xpTr93u*kT{hpP$e`{DA|n^'
    'O4LY*Ny56Hu2o?OS)jnWHL+e3#4<EBi3EPI=#=WyB|Rsze7v-!c-g5(PCYWG=gFzStn^`4UY;a3i`mJ{9A2hK&rur6^jwDsH$A5q'
    'R(RD@?nqn-y!?$Babc(2qYU1`#93*Xs;ye9J1#O$n9StCTD6p)$qD3_qA(MnUb!A-@`Y@!p3VE?BiHGN7@o{snVEi+$5?oDj-^Kq'
    'DN2sBkPeNr00m9jpRShNnW70I(k8KKV6&xZCz+RIic^!J4>LvJ>@!Iz7m$vVg%Ys7={%)YoJ4-WIfr2$(~eursAOGTTWAF(lw3J>'
    '!Z(ssMPv2k_3Fu`{iJ>4Qk-!<vl2{Ix>l_e6U5D=uq|*Cb&wxhlauv6@QG@@R0M7{ISGvb4j-KhGXymZ&a}==Wl}kmQ#x-MrAC)*'
    'F_m-I1<G=f%D`KDPV&V^1^ri`|MtlbfE9>B9u{G4I#<dSksSoq;P_QM^DXNGV#M?`)Gw6s1*%^NFp|CN&tUyJDooS3{$}h3GR5&N'
    '<fb1L*#fsv5NR9uG}Pq`VKAo=jAoMN2mZi(h*Y`+{~nyl6bdkw9Ee$dlS&upeZG*-Rdb~|UnwFT&1r%ZBEqP&Dk7UIqPu$6g;hF<'
    '-r!!dj++Em(U)XmNq%_P6^{%}=1yz1lK}TLrOLy_&k7P#VJcVhiIB_lLo$`e3ZYDF5<MnC@&};)NCu7n&*<?RNLn8=gf+KR$vXhI'
    'mg=1r?1$a>WF`-MGoi7<h@gRxw#&?##}uk;)Xk{%>Q>!Mm6AOIiY8O}EL2pZo=wfT>)WY%Ru!%}PG%-27dKFtC;}bkvp~y*N1<F!'
    'm2+k)GnJyzP9aClav$j;wVGF@D+Q-eab>GnXbo3a4%RbBS4vlnXAXu=JyX;w6SbHsV0%5Mv9@IsRVtSqNmT#Wn!8CCvAY6_ZUM<h'
    't5B19WXlqPIl`Zx8Mh6)OSjXV?6|dl)vZmgw<M>-$HW#hMjs|pzi>pAex=fIW%fm_44XR&REde_1$EC_JsY8Wy3@5%r4*riZp*%m'
    'EmA>peqz5b^)Yj(k6X+biAj;|ERwmxoVC+9)nuFbmd(mdP~BQRQ}g!=nRN7C!BmYo?WMeoo2<D#$7^)AjEP3o12j;l9ie497)q@N'
    'ZNux?tOW{eBw^2|uvYM~Rx4DhrQjZd^qYW&igO0titg!^Eh(=sBeTED2I_CaJ~YgOB4{c;3B;Dfe}b$7#igZ`<Nj+pa{omdg27T%'
    '0?bj_h^xR)%$+ol<ciA4TE}1<r=3QG$_dLj=jKsJ!0x6d3ONuM#cIVV<*j`=gMi!rpv7TQqlEPnyr&zP%NJ>Tx>k2<LES%XXfLex'
    'Pe*T)s>NEdnD^DfC_LaYsqTq~kwbelq*JQ}KubHIkjk9dzDkKdmBJ}?&}{M1J%|ACGUL?E0cTEcfS!mNBCf`)v<gfYt7u|iMVwz&'
    '>-9<{nJHrVtX54?pL0sdd;wnLV#uqP)r=vOR~p{>I?PvYlwcN4gRjX3xT&nT)oX3F&<4@l1hHC-TnM=BpF}PHAy}%3;4o)BxUt#_'
    'QdOZ=)dZB&n-qJ^=Y3tctN1ao9NdJc+A8OLjx9-JGAVzT)BL-f=Kt|?ny+S(Y%;Xk+Ey^_Szj6R!W3E0h4WqecpB3#?dsV$nT)hk'
    '$+;SBr;-JNMlYXictXQwtZ?@Bs4+~}3blGf>$Xall<H9kGtNl7NEIWJwk&4D!9_-;ZchV%Gk)s!QhmntQ@2-Lw^*xum%9DC)a~D;'
    'ZvQ_qbvs2iQfb*Sc+&hK5&-kV^Pdi1{{<%08Gd>PlLw7FaOLt=I(It(x_@d*$=o?0(xD26X`+dv7+Dy5T>&CVSB4O!{PBmT<jZ*-'
    'kI4$C^i;>$pdgVQx8Eg?p|;aT?Df%Olht^E$gg!;ZE_RUcQeq9h;Ty*P)VIknSMh+4d|Q~Pxwv&Ri}B{>6S-1&G6?KOe_6J@p(6F'
    '7t-ntujz6jOE+`4(Ur3NxZ<*V!x?BQTZ3l2di=mj!uQaSk!;pB%PX?$W5mmzR;(<Y#Q%rZ$*%$mqL0XvNGy0k1wO|PIx|kOR)xkx'
    'UsL%ae5VcGbkz3@e638^s!pAKgH}>?uhCdUnkqx#IetC?lTL8pur(+et1Xz1_?hHpawEB#Br+!ST8+_bXs+VIe*bx=w;E5tlQdcC'
    '%Gd{8SbzTL<JpAlogGThQJFfL$rX~BOfi|C#{c2q+*+l^-~%nh8KFzi<T75_SXwGU`D}JMxs=bPlcgE>QOv`uLVkIf;neU0vNCCI'
    '(ybvz_{&5lo7|k7PG)n^konmJD>Dt40qjhd(#dQQ0jp%IGmfKLDHhYoJbatZ!uNa*z85Q%87IxnP?16bnwTymXP{`dfK%fXtEFPa'
    '9~*f?m(z3Jq0ICg`av6RZ)eKhq2hw~cs4hgFTkcYUzm)0lf?wQNN$$1xxz%;do-VTJU25JoSfLfQhK^taAM|spP4KGN&p|zJlz^i'
    'fC)e(;eI+@$`tb&QIj+9HB*4`CG+W|_h@zjMwzeVOHOPS`k1LyN;w~GYCxUV1`G-QJ(R_N?NN1|mGYVLd?q^qpB~SpCx|?{UNa8r'
    '22kVUl3Wsx$Me}qER)G6<Nz@h;+m_5I8&O=73w%d<h(D^GR_7lQo5ZJSZ4sJGlzJkpP4A<6I-x!&y>sMbYdlianDY+02=^b{7fP-'
    'M}Ga>wE2G9ge1@bPh>XdPozJSkLPD-z?l-v9k<0khUm2f!fDH#zNOefw^qu`RAWe-#aebIhrecul_K6aiyf>^m#Wp7*zyt(z_RpJ'
    '3@$}AqRC=%Gco6nWFq(sYhfZYV=qo2wh;jU6>A#AV9K~s>KP}4IOq3IH2R%#COfA{X`+zKCwUP=L5u)rl}xMK2^PJ`1pw?ev;yMZ'
    '<C&RU;!)yLo8^24iT?3i2H)h9sGyaz6M%$>6)=-8RRM3-3IO`gQmw~x_S7{2gyx~bToVD1H(koj$2IGkDk#=Lud1zX+(|r+Ey0*I'
    '1*=#7KTCv(T(yL==GL7|CCBqu$pXW{`O7UcO=+G*;H74={tu`Le5a7{SDKb>>W7qWDN-Ilm+3tZlGN?=HsdkhQU*QuJB@g3LW;6p'
    '>nW$_p!a5CB9@3r|4m<{&Z*0XZMW4%vV@+OVt@Vc=39UL@XbGceeM^3{qUndK%*G52mZ)7V)_^S;HYcG-YWcl(Y2z1nK6)HKY;;$'
    'LK(O*!xq$3A-K>@SHdEl{JZQdsUn>P?-!<^^5F)?xq7<abH&U3b@8-Y>34dlM;w5UHFxr<BQX$wsZuhVNzKrWI~?L$AK?(81O*s^'
    'zl#)Cj-raelZ^JK23Sx748|Hm0FLh`a99#!b$KIWhe0#JJYfj_T5Iy3PsEbNLJC-PDOK>nzbU~#?t1VqMGupIUGzGQ9qzC6VPcCW'
    ';8xHv1MQ8m0mGo+|G50&e}DJ4|Ly<%xBq(Y5`y*e>g1Ep#*#B75GyuDzk;t61dKq#NMDFr*cxHfMfio+!|;}}$Y#1dhRlirhP|C^'
    '!8E%L-S7Y!ZzASYFe(+?3u9YB(LewC`)<Q~S-=_rnsNT}hgKKibGwtr|L+)0crxeDIg#~O23cc3FvJ6e?}8uCw>mw*8)NXfYOjTm'
    'X3~ViMT0ht7-HjMebHc$4r(;@;lN)i!l6-3p`6DBc*DqNfBALCYvI7!y~!tl9&$(z1^7o^?^LlBVNrL>3?mvZ;^<2o-@=SWv*{$L'
    '_nq1-`Q9eGZFDc5U0U8w_)Oq?<(JCyBW@VIlt{wDEq^Z_!yRqRuLNwjwbG;`g|hVL<!CO(hqGtpmkqbF=Ji6~=d7?^<;e_eX}eu)'
    'k^F~Gx4bI566;>ssjlpm=VOPTcoJ6ll81QE`Yr4k<9v9Yq^Ro2dNbK&u@N&i5|xpAh>D6&RI&V>sWEt`?}(MDRd}NU=hmBZ+;Ix8'
    'r8H~tN@7m>1Xq~-`WJJ&241h?osBWbJ^i@9M{!;oYq7*aL}*w366_1M4#&N!xr=HwYGsM%ITPQw-+^xl_%G$aE?CDSz&YYAKh9kT'
    'P4H?~><a<<v)LWjEC(7uc{id>RGbd*H)Hb!FZmsew@O>|g%lA!sCjr{TsCs*kwl<a3Q@qikNg5Ep6jeH;D+yH2ll4jxF0yThcC+W'
    '^heeVq7;YPgb`}g&IJcQr)Su#2P|6N-9hyfR}{X9B@+Hmi{|jRHI>dLRZpTnI3ZYfqp%iDL5VHuIySs^ak%pb%0m3=t>Lded2r>r'
    '7@pr1!*^fTd3|qQ!o;FGltOcG>n^6S#q!s_f)bR*d*?0|j49&Y*7MvikB#WWmzJ2?`*VGY-BiYZ;5RBI<y3JRhtXFdmH0vcjEd`&'
    '%Y8%?J0aK$fC3XU^>3>tU<K~K0ec1cZQwnrh*q}t)y$lUbTRzk7RmV?@!-8H!)ure*h1$v^*SQ7P>=%Gy(%bys{o;5cHQKfPZs9='
    'ypfEqrEcZfT#H}xMmKaFuZ$3(09jgFK6^GsSx>KOGQs5Jx9;D?oWJ71TUUn{t`6S(l1AqnPulYS$w;v1$_cB(s%#3~i#n}FmoGZ$'
    '*X$CYZ$Ihxpd%md^*SD~atwH_^Ynoj#mu*Z*Y07?Z=MkDiLbB7<@-XXQH~iP(|u=X&|Po$^d%KxU_zFT!q>y0i0`@hU?ifhV_5~}'
    '_%65&xkd!jqk)TV2Q5#d5U8%&_?HjqB={-1FVZD;`9jz29LJY<i%BvYdOjhUt+~fzxXOk|j(z>+e-ShXzx!nP`bA6v&$AIr(zQ*E'
    'U7y=)uDTGx_hWkKAlw7xL;T<8S5eKMJu5|F!i+>_F<4=df_i5OIlitWLXwT2RU`N|RrAPRYTVw#YoJy%3zk#m;FVBwR;)>hZ_(<R'
    '#TK`9$feLw50oW5D8jIZXh8@<Pzyj4ceWHQ^Pf2rZiRUg2o`z7xwO8#YD?;}`eC(JUF|p5y5*&1eREUJD;^f~9DP@{>@uHrQ}{ZC'
    'd+Y?)O||>oRrx-#9c~6k>91^xU$j58$l~KrY{j)3sqy##+3bVX%Y_@jC)7eQ`aB><CxcQ-A<yLom#zw4VU)ny5b)d@ah{!^5VGgl'
    'W-L)xV)bQMh9tQ~S79|~*S&T3B)r-7QROq~PPJ^dAL2@8d@vzJDY0xZ_;lyN8(*q??<O~)4C!y*KviY%*&TmaGJZyQ<_!rS(&6?w'
    'A12n3tq(8UcyRG!&Lb{Gd$3<pZ{i8-b)cVjt}8i3Dcg5JW~iw*I~2nkZ($1ZcP}aJjdG+@mBA-4x!11@Z=O>a!%ydT2EPqrW}EJX'
    'Z;j#?WuIS!kYoabx$dvuz-|!$N*gcke*v$rlG^j`c~Ut8Y7YZY=kV8CLEcD2z?Q{i4745zv8}Qw%CUkIRDda-RxGIBBk!c=<jc4v'
    'XJlg-Yo^%*!gg!cqE#&+P*pAwHw?TFFRmqL*6qq4aTrZ<tGennYN$*aOnh4^_r}KA*XRM+cQ0a2`(NE2UO$I~uyb|r#$}<@&TDsv'
    '7p{#}`IR7k^$x8Ysj&R=h8SMi8GNv7FSp^%od@sy9P`+Z+y{6y;KhhxLq%GM{q@6teNQhP?1M;pR=!s+kS`5Cc+1efDyIH`O~(`Z'
    'W;Gy13GFTUBP{I0^lVITK%o2LUJ5cI9|P}LM(&tNNOg>D3`RJD&5pNzg028dZMBn<QI}f%uFum@;jDw)QY4-PGI0S$<5oAaCwU3l'
    '4GtH?ODA+LiJ|km<-?thvzfvG>~S~6^}D0Ad8$G7qBG_BGfU~^6uAV_@opmZ)0WqaV-PQ?7IJ9{u21D*#Zc7x1R&o~hQs~L>A?|A'
    'D^1hqzhlQI(WJB_qI);R6+r`Rw(!PUqqX7IVhgcI#uKsM0y=(Wc>OJt+V6k1Lr3qD!0&)~6iPXt73SWVmJ}`l<gCB@lh5ic`VL4|'
    'Yt(9QI&#pKS;n?R@fz6I{tOl{j8g)P8iBbDQR_dZYzK_!1R+?>*g`B^*~jSa{m-rk@unHWY|QTsWHPWA#Mki38$&3wFJ(lb4Ao*^'
    'XjUR5rDh+7u#}QX5d^A1gSUT!5D!0)6ZZAFk5~e+{IifAsE(Qi^QI`HiNS&QAUy8R5N4Kv2!p3#)E-(_MDo0!XM@w6Zzq-fsRp!E'
    'X6r8=h4oOuCccZQ?91ipgwzcYi)dsbw~v683EP;!P+tY21du|0yr*&ulZLX(i5T9#3rHM(aETIy9%|1I-}&<X=P<Z?cLr}?CDrTv'
    '#leTS#PHL9Lz;WAb9?Z|+a}@^ZD67|D-|0#e+Y8=)yZU4p45301bI?&^BmBN1Vd);qaYPBAFI{&I>in+)IGf-(9z_H)){z-7kqNl'
    'X^|<WF`*oa0T985>FUA>)D<Y1UQ=g%l{)FEM{rKCxwg|=6?pmx?+%tK)qDxdA|%I)B3n3?FN#b~6m!sn$YiHQwuo-)qL3BEyqM04'
    'nWC5}i4y#8S`^`BQ50sxOj_i#SSDK#`I#Rbhi|3qu}n5CN;4vpFF+F|Xf^}?O^Zwh{z6NcG<1?r|LAyz`Z$&;6a;+DL!VG7mlL@R'
    'e4CyT`P{Kgu^_V0d<H(IMV49=Ic#)V<O)y}{s$iblpFv%odK``Jop2UP2;#`L<yeq@Kl0^vN)1#dRpLUi!-8-$DZ<{P&}4_as}uD'
    'kT4CM0R~{)*))KgMVvs#2<;3&n1*2#5F0-_o`p)8%*?S|1|Uio0UQ`eHV-frafl)d2+8DTest=QDVS%NQAH{`{hZf4?e$!Ph;&N1'
    'm|6qfsBk8<kjmu(=_x-azO?i2K-pLCe|`%sp%&rMj_SP~5C?-xmzW0}0Cs1QyrF{ojodjuxOh&n#5Z?_w^1F|JXjvzsEuZP2`?=r'
    'F`h?~v#4w)lNiEfIq6xEQt+fqZeb*U@Ic~XaI!dWJxoOkEtj;;Vu@rdmc+Wr7`~tr4|Cyn+m4?p5J3_3*n~F`Bi!Q0`Pc-X#>73W'
    'JI3m!IfpQ+D7Avw*OIqPT<ZXGt&nEpHAkP<ph3%P8V55mc#P3I>i|cCim3LQ@;n`Hfyje10AZ=LJb}qC{O@QP@IPnL{2j3fd<BR|'
    'Z9zN^g)dQjP|_hFS@#P(_RoI=1mJ|K-*R5nBhD^O3Cli(AtcWEbOPJPJwgnK=)rrJVTb$q@Qu&0ChdWJ8Tiqy2XEeb@W$O(lFY}T'
    '@t$xo7ECfG9VxX+r)3SA^W++kWGIaab_?;)=~CeH2x;Xz@adR20jWg>y?Oc*DZPBd5@_Nt`}O%cN<7}}uP5mh?mPPH6S5^zhEyj{'
    'v|0$7YBtHfQV{}gzX)atWTnwXS74n{Rw8E-fiZZJ=2mzoxP_<A`kT+Cth&MAOTc{wzd<#_m$O7o61gPKV-wa)PQ(VkdyU*leTDA!'
    'RUBq)!bj^w?EdYmF-6HlZC{_eC!J1V|7S$CB4vekD+aX&c^IE>YlgMwdYALOWV1coUiCpkAoiE6_F<2=4m&0Xn?`S73~WG!mdo6s'
    '(UiQsIFf(J?^b$83T8C2hI9g!HK?pLI}r<<qik_cie*qmvsd>F=j-j3IWF{446|TkNIok~?gB8>qnv^d79cZ?i5Pkga2Av#J7#cw'
    '2X#c{ya2z<jB+}2y95#%mZ()NWmHSD1n#%k;bb9(+327_OotZqFj)X$C_ne46GRV_TgTL#srIuPQc5(<twp*EeSPj4f(zn9lEMUl'
    'V9$Lrzf5tjIXkApr6EpLuJa_vn@u)a81pKLRJg3|L6Xn3HbxVScUsxapqM3haPdnko#EX|N4C{g&6Pf`8V-qu<>ZnDk#co4A_a~n'
    '#<sR@VzJQiG2LWf8wEmuKAVdE_!0t}-;AL%%PbqKlsA-wCT;fOmwy{L@lcL-XXa5E?6@bmld&)(mxAv}$_zEQ@cG~~-sQmtkT?|{'
    'nOn$JmgvA@L_bZ_IEO4)b7x=7%UV9e+qU8&v(9D7K(>gLr7TQ#eZ(f$%DhqY#ao2N_fV`)swsYhJak|v(Hz5S&ZvfH#!4gk&%-m8'
    'zYzn8`7wZLJU{;NkA=zsfDwApt?wJLk~pmq0FOP~7GjI5|KHoqmCj#oiM9S;u6vEYd>orq2sa|(ANZeNzLHx0-V`X)2~hEpTEROI'
    'GZ2b;R<o?CPlP%X@o;ws5`cwRq>9pXaA!mRhIY}YO2|td8>=mK#UrfDlly|N%Uccc6*^-RW$wqh?Vi(J<JxMMF4qQaN1!kZ$@#y2'
    '`1UW=)s?|(cS&hd-+V;~^VXZ2HrdvE%+RS}xVUEts3WL_kY5yDI1Z>uYlrd+(R+{CC>d=ybp(A&aOacorxOQH9&z{sfMR^%8+rRM'
    'W)#LWxV$~%<vuYnhxbrm%O!2S$WDEom((ihqi*fu<XZLxnv?vg^h{Zs|LNJY@inOb)5ji@jVF||b9*dLZd({bU&&uy^f#)Y_+B60'
    '1T@3@%l|6SGw6-a>FJlh7I^M-^?Gc1>8HyIl@84W&8D$8N^I+`%mMQ|oprz%)n3E=W~;lO{+nd(bcFTx4Lpp%V<v(QWd|_)!LP5G'
    'z7&WSLg*GxiESpu^*D#KXLm%Sx3_4>Ea#8}u{3OD$pV0<izH*1{QScPYSP+8<25a1o9OmBeOfKNa`*<9AN>QDs_`&#U(xR1fkxF>'
    'pwbA2HcKeffo)FEB&IhO1{A^N0_e&u#CVeLfA*!EV6tZH{D$1WzPOBgA89Zjyt+HM_9fZ(cCJ78*)`MlyT-;8!}jscU1)($kjRum'
    'hIHldY}!X>0mbK02fzZmugFS<o!%w{`=nP6(#K+8h$PsS)|TfC2P#C0!YHg|bfjYFkx9==9W7yyRE{Kk1XV?&?w#wy-CKj}H+(ob'
    'Ma5Dom16k`Iu>r8VL?}5K|4#?<rFI`7_ipqxbX_SO871a?ee@P$ToaRDi1Y$001RJOCaY_tVEi#FMN#0g9w(iykGkYE#mMr`0ZU|'
    'M(=<2G5oR)(d8jNT^>=WD2ze{FED@EpnAsBjc!j5c6Tf-ZA&q_In>uIwI;Ex?J9BsGSR3r7uwPK?CSRW)F_TTVC~>bF9FSnXg<H7'
    'dYqL!7Aa)JxR|*v#JM7Ru}dWb)KwhwL<}!B$c7RoF(Zq*fX5)ABM57Ns)yLuum4G(Co!&OM`^iRN}%wGqlrwZ{4%%}MQ=x#gQV!t'
    'z+koPLX7D`FMmF{l^Bo*X=*LYQ(Xicy%T8kJRj;PdwWd$Y`hn`>eXCO7|Bxe(6P38ayOi=@4O(bKBN7;<_vvZDqEHd{NYAJyCv#1'
    'NYAiX@sCRBr_gA2kA^j={2wTnCo>5>J2G;%l=u6JiA@W8zvn&D_nhi1Z0U=(T|aL1EPdOaC8sqjT(uvedVBkS0n{;MZv'
)

st.set_page_config(page_title="Birthday English", page_icon="🎂", layout="wide")


def setting(name, default=""):
    try:
        return str(st.secrets.get(name, os.getenv(name, default)))
    except FileNotFoundError:
        return os.getenv(name, default)


@st.cache_resource
def database(url):
    return connect(url)


@st.cache_resource
def load_bundled_ui():
    payload = json.loads(zlib.decompress(base64.b85decode(BUNDLED_HTML)))
    directory = tempfile.TemporaryDirectory(prefix="birthday-english-r13-")
    (Path(directory.name) / "index.html").write_text(payload["frontend"], encoding="utf-8")
    return directory, payload["lessons"]


def teacher(engine):
    st.title("🎁 Birthday English · 교사용")
    password = setting("TEACHER_PASSWORD")
    if not password:
        st.info("교사용 화면을 열려면 Secrets에 TEACHER_PASSWORD를 설정해 주세요.")
        return
    if not st.session_state.get("teacher"):
        with st.form("teacher_login"):
            entered = st.text_input("교사용 비밀번호", type="password")
            submitted = st.form_submit_button("로그인")
        if submitted:
            if hmac.compare_digest(entered.encode(), password.encode()):
                st.session_state.teacher = True
                st.rerun()
            st.error("비밀번호를 확인해 주세요.")
        return
    if st.button("로그아웃"):
        st.session_state.teacher = False
        st.rerun()
    st.caption("활동별 최근 저장값입니다. 재제출한 점수는 새 기록으로 갱신됩니다.")
    rows = dashboard_rows(engine)
    groups = sorted({row["반"] for row in rows})
    selected = st.selectbox("반 필터", ["전체", *groups])
    rows = [row for row in rows if selected == "전체" or row["반"] == selected]
    if not rows:
        st.info("아직 저장된 학습 기록이 없어요.")
        return
    columns = list(dict.fromkeys(key for row in rows for key in row))
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)
    st.metric("학생 수", len(rows))
    st.dataframe(rows, hide_index=True)
    st.download_button("학습 기록 CSV 다운로드",
                       buffer.getvalue().encode("utf-8-sig"), "birthday-learning.csv", "text/csv")


def show_database_error(stage, error):
    original = getattr(error, "orig", None)
    code = getattr(original, "sqlstate", None) or getattr(original, "sqlite_errorname", None)
    code = code if isinstance(code, str) and re.fullmatch(r"[A-Z0-9_]{1,40}", code) else type(error).__name__
    reason = ""
    if code == "SQLITE_ERROR":
        message = str(original).lower()
        for pattern, label in (
            ("no such table", "테이블 누락"),
            ("no such column", "컬럼 누락"),
            ("has no column named", "컬럼 누락"),
            ("primary key or unique constraint", "고유 키 불일치"),
            ("foreign key mismatch", "외래 키 불일치"),
            ("syntax error", "SQL 문법 오류"),
        ):
            if pattern in message:
                reason = " · " + label
                break
    if code in {"25006", "42501"} or code.startswith("SQLITE_READONLY"):
        detail = "데이터베이스에 쓰기 권한이 없어요. PostgreSQL은 쓰기 권한이 있는 계정인지, SQLite는 서버에서 파일에 쓸 수 있는지 확인해 주세요."
    elif code.startswith(("SQLITE_BUSY", "SQLITE_LOCKED")):
        detail = "다른 요청이 데이터베이스를 사용 중이에요. 잠시 후 다시 시도해 주세요."
    elif code in {"3F000", "42P01", "42703"}:
        detail = "학습 기록 테이블 구조를 확인해 주세요."
    else:
        detail = "서버의 데이터베이스 설정을 확인해 주세요."
    st.error(f"{stage} 중 데이터베이스 오류가 발생했어요. {detail}")
    st.caption(f"진단 코드 · {code}{reason}")


def student_login(engine):
    st.html("""
    <style>
    [data-testid="stAppViewContainer"] .block-container {
        max-width: 38rem; padding: 2rem 1rem;
    }
    [data-testid="stForm"] { background: #fff; border-radius: 22px; }
    </style>
    """)
    st.title("🎁 Birthday English")
    st.caption(BUILD_LABEL)
    if st.session_state.pop("registration_finished", False):
        st.session_state.student_entry_mode = "로그인"
        st.success("가입이 완료됐어요. 방금 등록한 학번과 이름으로 로그인하세요.")
    mode = st.radio("학생 입장", ["로그인", "회원가입"],
                    horizontal=True, key="student_entry_mode")
    if mode == "회원가입":
        st.write("처음 사용하는 학생은 학번과 이름을 등록하세요.")
    else:
        st.write("가입한 학번과 이름을 입력하세요.")
    with st.form("student_entry_" + mode):
        student_id = st.text_input("학번", max_chars=24, placeholder="예: 20250008")
        raw_name = st.text_input("이름", max_chars=40, placeholder="예: 김하준")
        submitted = st.form_submit_button("가입하기" if mode == "회원가입" else "로그인",
                                          type="primary")
    if not submitted:
        return
    class_id = setting("CLASS_ID", "class-1")
    student_id = student_id.strip()
    name = unicodedata.normalize("NFC", " ".join(raw_name.split()))
    if not student_id or not name:
        st.error("학번과 이름을 모두 입력해 주세요.")
        return
    if mode == "회원가입":
        try:
            created = register_student(engine, class_id, student_id, name)
        except SQLAlchemyError as error:
            show_database_error("회원가입 저장", error)
            return
        if not created:
            st.error("이미 가입한 학번이거나 입력 형식이 잘못됐어요. 이미 가입했다면 로그인해 주세요.")
            return
        st.session_state.registration_finished = True
        st.rerun()
    try:
        authenticated = sign_in(engine, class_id, student_id, name)
    except SQLAlchemyError as error:
        show_database_error("로그인 확인", error)
        return
    if not authenticated:
        st.error("등록된 학번과 이름을 확인해 주세요. 처음이라면 회원가입부터 진행하세요.")
        return
    st.session_state.student = {"class_id": class_id, "student_id": student_id, "name": name}
    st.session_state.notice = ""
    st.rerun()


def student_app(engine):
    student = st.session_state.get("student")
    if student is None:
        student_login(engine)
        return

    assets, documents = load_bundled_ui()
    hub = components.declare_component("birthday_hub_r13", path=assets.name)

    st.html("""
    <style>
    [data-testid="stHeader"], #MainMenu, footer { display: none; }
    [data-testid="stAppViewContainer"] .block-container { max-width: none; padding: 0; }
    iframe[title$="birthday_hub_r13"] { display:block; width:100%; border:0; }
    </style>
    """)
    event = hub(documents=documents, student=student,
                saved_metrics=student_snapshots(engine, student),
                notice=st.session_state.get("notice", ""),
                acknowledged=st.session_state.get("event_id"),
                key="birthday_main_r13", default=None)
    if not isinstance(event, dict) or event.get("id") == st.session_state.get("event_id"):
        return
    event_id = event.get("id")
    if not isinstance(event_id, str) or len(event_id) > 80:
        return
    st.session_state.event_id = event_id
    action = event.get("action")
    st.session_state.notice = ""
    try:
        if action in ("save", "logout"):
            snapshots = event.get("snapshots")
            if isinstance(snapshots, dict):
                for page in documents:
                    if page in snapshots:
                        save_snapshot(engine, student, page, snapshots[page])
            if action == "logout":
                st.session_state.pop("student", None)
    except SQLAlchemyError:
        st.session_state.notice = "기록을 저장하지 못했어요. 잠시 후 다시 시도해 주세요."
    st.rerun()


try:
    engine = database(setting("DATABASE_URL").strip() or "sqlite:///" + str(ROOT / "birthday.sqlite3"))
    if st.query_params.get("teacher") == "1":
        teacher(engine)
    else:
        student_app(engine)
except SQLAlchemyError as error:
    show_database_error("앱 시작 또는 기록 조회", error)
