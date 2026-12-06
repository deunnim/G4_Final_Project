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
    'a-0)O;|u@!``^Cd>|g(^_wIL2_p6V)zupDV<NUel_*JZ=OMa-@{loU&U+?v9+;jGSx9RMEw%vXIv)+wOr?+`)|E(MQ*SC6`_j;dy'
    'oI5erWH=3Xl_B900}31o8-fP!MBDqn-Rj-g?cKQy4V)N*8eEm<hl9!_l;tOYK+ss`!V|Nk#OwNI?{{yV7~`@;Dxv`?l&;^9s;Adl'
    'II&bnPzvGYiRJ?IVei|`-i<A%_tuTxjr-32hra<lsh?YK^gh{z)|}prf8YD|R>tXm^hf@C=i2`DUD<aYBWMQ|Os~@Rp(BL&Qn2iy'
    '9xDc=LRz655vT2z{YKTh2w$?Ozy1_TYh$tiZSQYy^*+1obno8lesi5ry7Arq&8trL!`m5&FH-aR{k?lT-7oG71fAahb!-1)DE-6s'
    '-gkGqAKl*j7R%k+-`wf`bw|T|5a}h>VqK7fL3$!QRNc0l4Vqp9-oYBv3aTsA^JtjFfcM_p?%n*r`P(}m8e=606{DF2%cPwI-H(LN'
    'Yn6$VNXB=r?(J;TV7~Q6@5W`P_x;Dn&+un&=W_SjSKarnbl<xj(c?%q>pWSlI_)LT(Xnw>fx7|+^`D%R%^r|=I=xndid$Z((}#s$'
    'st4q>QOU%@=fDIyMb#oMTbfwtzPUx*e`~Y%&90IVf4aN>{@wj|??KTC#gI349pE$gA62-sx&O(pfeYW*|LiMdFq}rWuJ=B@2Cy#o'
    'Zhq0d22}qJrs{pH)&0W_WZ?bJt|KE}2OhlwFm7G}E;qOl#hd6MNn`9+sP&VUQ<5D}QguRNPcq8se)}DCB0^n*iQUgOg0>AqNO5|A'
    '$8cpC$8F(BAo(h2jZVS&kH7M?--6CK`yXuYZ*9Wxh;pLZiZXt^2EwoV3$HGDFl3>#9;~#SvJgTiPmIAQ{_M7$YTz`zpjr3u7mTnh'
    '76Siq#R@Dw?Uqq*9SZ}Giob3<`uNje4PQb{Cj^Q2x69i<b(_s~1@~{4Zz#x!?+WOFqW0KIoe46gQ)DQ4#*sWIC4o0UVD&yiE{Tz+'
    'xzK(8ZID^OBfZV-?z<m5z0bCl9Q*z{5SN75U+w|_Ik>>w0a(}H1;*L?;VQ7nNvC)FgT3$m75Q)P9&jW4ys`!02o}idPi{Ni?SDf?'
    '?Y_6W_sy5cVaVW6RdN`ucls#35D^9k3h4jZYp>;;mm1D;^d;jw&##|%>i&5T2o6QtxN6g!EPEAqCG@C>Vr7kl#za=^C^WBV+De9$'
    'D>5*uU(uHkHdEk5E2w+g^8z<|Voa`l5>Qxa`OP-`sz5_+hZf_|DLEa)5Z9;T*`q(DWh!F`J9z!PA&E0iB(>n<FEtUCL0Dke;#k9{'
    'pYSiN;tKv4hu1#`^A{|^MaP^|r$M<s53lv&g~Z~-W2a!H#kY?+uY!fe^{{!K*--D45R71}&&ysv0v!gGtF!>KqOt<YNjtabwV$nf'
    '`17gt=c_5dnugMK4=BWAf+X4yuY_I%uNo`$x_AkaoDeZyhVH6YeZgzD{EC7g2_Lpk<5%-_*lv05a@|MZDO^M{PR;k~)v(mrNCU#y'
    'wKb67!CJ2AqRp0T24VXJz!9cws^f>JB>?fR*lw+O8G@9{<rvmR=IqfY&K|`cg5AE-;AJF)4y0WAZ8S=p;n$p$=wTXY+g@ok=J9>h'
    '>yBS7R$A-Lc93hifZ*~ke)0S>Cv&N^bMmC~4A@V(MzEGjABTnK?9t;dxa}oTE|t!;13(+Vq$Z}*xv&l_4mx~B;1Z!tEh-A7klV%Y'
    'B3P172VjddfF!?k>nq5=omKo%6ewnJ!F>hj06g)l5IJ}wO#oM#@Wp#NK<=)GDSWwM5XN&WOQ#!dGh7PVDM1e&t(F(A)Z20d9j6ww'
    'oD_dLbKYCekll9932F}g3PojEo$xEsr=0L@zRF|EOeYuzi8#;oa2TkT^Vnm~OXXjI49P)5A-_yRy~bjDDJ>8~9L|;K6V>0~iGhPB'
    'O2qn#4Eu5`ScK1EN*ntllIJg7a+3H!aIc_JSQ5C^TEX(OKv>@kQ{t5;9!;vIxqmRy^|searHFil`MGpy;lH1L>BU?~EaKPJMQ4wc'
    'N@@~OPt!~#L{}$`LMkE;u{y91R7E~fB{t%NZ*vEe<dKw8eA79W)g^o<Efe)p(rsSWib_aFROzVzWVhQ;^UG$Xa=U>ngtgg@O6SND'
    'h3TKhj}as_O28fT0azYpMh?|XAeS^iWG96n0Xy~CRjBoIKLi#8>SH@3Jb*YJekm;|Mxf_h2%1901CWL+LgwJ_*zn05N*!u8nx{|<'
    '3?t}5oO!@H4ogw>96r-$A%RQyA}0klf70bEf2TLEEenwg2#Klb*Cc(BI8+pjco0cIw?!absU$w<K=gOyY)c)XlDzDuVNCSd&FqOo'
    'W3je`r1<L6B@m<%s^ge!TT0|^G2u7(kAPSbON)39_-O;qsEQY|F&z1qacPiaF9An=A^8)@s2sHqoStUE)bf^tRZmGEQK$kO+e*cO'
    'L5DPg(EL-qO{c3KEQ+4h|ENC#_mbX``DnTs&InjEyo>Fp#g35p$k?28Bw2E}hlET3%l}badQfA4)kl67e_!*fT(bxtM|E=0G-A}G'
    'R%YU)agIcx-+IGSOL$=&;6*1g=y0asoH<42k1C!zf-Rf&OC%Shq%)SA7OP67hPUQC^U@11<Hj3|Ax_@Vdk!SEScJuV%PH*()CKI='
    '7;ff89K=AW>5>4QyRhQ5)=$GISK0x}5#BsfT~Vu8imIiPx&Vd=N@p%0d1Hfh6;pr)jS8p==S!)ykWU&vmjs`JS|{nMC`X@8D&bfU'
    '+$u0<(lU&$PPbiIBJr3)y74cmsW(x_2UHleSXCr~+PYFS7du{N=9K^jES^WNJj}e5z5r)t^Z9&Q>4w}TR4@UN7u;q_s;G)_B$F8{'
    'm=Xafvm7LL(z*@;1n2G%;yocM;xf94qZO<m68#AbnxZTQP$hB*8C!r?^0PezQae)LA7nH(MnEQQ={ww0MNKH7x`e2YFfp}dyCKBt'
    '8A;EK?aazVz|N&Xl3)#~Ip8oO0D);ty~K|R`XzJmNFao#s;_3ziBwLpBc!VnL<}OK_y`}KY=Z!SM_g_6eI@E?lk^EG0>J3>WKCXS'
    '`d8M*^O2NhBx|HPA{Lw_H+*TWAthJ_@lzw1SXXuP5gg%kOn@zoV_DkTN_CKv0Hf0t5ZrY#tTtqSw3)KOI*VLbjhSK~bc8-A3}kU-'
    'l2$;fwmo5$0xrA_q%Gkz))dMB)!34cR#f?24qCGnfO3r`Eq&vRTn)*m0Bd0;zC4~Y+jQ&oV2#AhvJb>)E`i-OPaz1nGc@niKurk&'
    'eXlX^cnz`&y=s=W?B|`PUjbTqS-+7LKgGhRpvU!56cFeTNTChvC`HQbAxjZLYaQ2;d0EU}T#0QfOKxM)`z6diUJx?MU{e4|Rw^h$'
    'd5IU1s+y%Dg*@I2)1+V6s=z4YpfNw{qh_(GSPnHH#9!7tuemUv6k{ck#bmPsN>(%$mm|^YBoi+p7okW~oD5c4a^iFYyaoA8lgkvV'
    'y1gw1F><Jw>#DX;u>rs`Tw@vGd+}Fs9+=SdF%UL#Czs3V76ui`IPg|m4s_o=E-?fg)o~$`ggT9{(_l9(dnsY>r9n~cY=F*5pV&&-'
    '(7Hf?0Zr~o%4{i}kq$P!#G>@H>7)pSLrpKJ{BQ(GXm3dc3MMRazC*b)Os6xJ-;Z%dAsXUHLP_?9K~K*f-T&~i*f8k+;fB-u^qt;~'
    't3Wc;xqG*+ci;OCHS-ihs01)Hl{UJL@}#$q;YSO4M$Sx7+R4GM0pN8Nq=AHhTRx!ti|q{Mfx<o9l&BMW&`IbXRT-P6YTfTQVR6o='
    '?rOeFLF`;RXuH@$`5XfBp2FEEbsW2TO?7&^_x-j_57j9f{23zC{%6;_?{8Z88!e9+6`v^NsUMFb#=y8|0L<DFEy%qaTiv_&dT-vv'
    '4#Mj|gsAm4w|iH%qL*l{<Lgg$dsnu_Yp>M`#Otlw-7mJB-p>Doj=<M*h6@LsHv%7g1VmmVv{2#6ErSZnjviXOuq^#R+C`L;^{8`D'
    '4}OouzbdHba=!}vMoOA`X(F{Tg#F#kDLGYg6eNQj6uwpomYXQ}t2#4Ib^rXf)B9|*`$rry989rS{MI!Xq-bk3x#7N!YdI5h;xBjF'
    'm_@v&;s6`rep&Y~_n3c(rxI&3!qdcein(OTHEvq(B(_1jHHtHDUeRW%`AIPCIfQ#o*~8{eT^i#k>Tbn*TBw#O;6wT*IDj;m3?ZB0'
    '9g=g>qSNJ0sjp(>w!p})Ynl-jXLaU94kFbeIU;2v^5(SNMa`Rob7W}(s6~hozk{|E&<GKh^r{I@0^4(uYe%4qJ?)1tG!`ipRMK!8'
    'MDAME6QKi8S<5jbRw^vU3rITd!tB3TYjz+%Yig`%^cZVTq7JbbyyBKm=2DRsU_yx2ro`&unhy#HA_*{FTv;xI2q94M{-CMy6qydB'
    'PwNVTuxSP;(Q-$gQ4|&kg)AeI@~iPN8k__*JJB>!=9U;9E~GjV*<gw8GHf87Hmowi0ankk52~XHS~Iyvqz_kVK^CRh<JxvxV4uL8'
    '2|`$16`jtgD1~#9WRX3Xj$8`~RLEHGBwvu4oamNJaEwXE70%wDQj{Bcd;0DHJ%^md1<?T`0^<~oZ0jy3;-%7PoIQnWDG0-->llxF'
    '3d*FwN+bx!$0rGG)QnGg7!LYUIfMlQsI23b&ISBBHM~Uxm)wnt+{eNd0=24++w_0wwL;v5Ef5}hqeQ0@V`^Xb#Fz{W8xukJu&zjp'
    ';%L$7Xmc53_MzaBXI^^xm4A5o*~3Kb|KgSB9wchtvBLIq`NY8epZK-56RDaB0sO^Q5VVQEvtU*>&KHl>rro)6b)Fx`Wz--%w}8is'
    '$EtJF)mavr*(^$lWfjq%&6ZoiT0_O%X0yvHur?Nt&6Q{8W(%UuBHFjbWA1Ea&c!<G9$LlNZgqCH3@<4DRfhF(op=apYq9L63Wf2^'
    '>~v;kHj~TG34wQr6A7zsD<%4p7BRZ~in^2L@Z*}h?ALL}{=g>_ctU3=csmmkPaEOQQP8s)Y^(xMF{TnEStkkzFMxU)MMlyY1{pSq'
    'VY?2-%sSH?P%Yx@4;4ah!~;)hv8DLnjL$}qy7HL8tQj=SbmWKhd@~3s%%j-y>MkgC-n<NpFS1Fl&@H+(pg>2=0iZgDUBddJAh_i)'
    'r~`M+w@6e?AUQBv7>_f|N73igh>wa`pH=XkrGjDwC-2M{mBwc@!a2=|XGB=}-1yAQv_~<?K{Jb?BT@Wwt?pfn!kF=iBmVK9q^M@B'
    '-LZmn;lIk99nh-Bxg%_c;*g_Q;{rWLoxtc{*?_}(m=y`Fb-18n=6S$ys;6~y1+X@dJ>J#Xem$jLI(bnuI_g0zIukqUVFxU8xO%?{'
    'shtOi1qE|y<ny#>oOflsPHft9SGCA|iByap2&w5dy!r^Ic{BtDo#?S+?9J(7O)ch1M!{Jc*ZJ2PdmK-#=!8+!oFEu6jzvjQcl18f'
    'o3zDI^K=A3=m&+|G*;!Q+dsZNS8g{t@$l@3n~`i3xgHx=d$4FpN++;tLRk28b*fqu%_kkoILz=PC|bYFQ1;o{q&Fp{!_@dpWwLC7'
    'IaZzWW~+G#f|opd+D}$zm4um`DU4Sv7|_UMc{W1BHP4vTrfLPRrjEYMOuN%l76i}proC|qp^D~B%f=$_$ticNGCf_MF4$O1RcERa'
    'M#8C}Np&iy5#SLG=%`l}#etA(2M`}DD5sb~7eST5h1{&KpS-Jhv}%&@of>jztRPps+IV#)BXpefynYzX7EUwKf=dD{udwnf;=mHm'
    'lZiPKV<~;L`8km!Z)wJgJvFI<&)G*froD<cYl{?|($-3<P|ZtJCFq5!zbe7gF_=DcBB2d&s%5_20{w>9VS44{#zSmk4XR}E@Xx`I'
    '1J&#DJP@6<)XxKnlTHMjjyoMd+L{Mqrs4-;s<m=lEisyN=%+q<c}rBy=9OwNTbQa$+4Yw_7b7sG6vl&&EQhUf-bEMPNu7ZrcS@fe'
    'v;AOX&j&h~af{zrwp&#(Fssu~!6Fdyn4V5V6!*!h1jxm5b!yTk23Rgx4pB@{C8h_<g7H{?b#RV$c2MiMemYQ0&05_Jm#7W>B$*H('
    'k(xa{u4&oGJ+xP+01z{3XA#FI^YP=W6GJ4?q>@A+f#~n72fFt#Dfg?Du<h5@vr<DAuZeb5zr{h)MV@Pl0;DA;8yV)xS@9+`GMVf@'
    'G2Ng2-MJ}mW-6*GIbY+CaqD#7j6NbufYWfk)$5OoX>?)5|HrHgCS1ol+dQvyA31h%BP5H4x5<JwRYO?SylmNPui>6-KegVPugMcl'
    'wrVc}HYMZym^}a41j{>;0F|Y{uZ(sO6J)Cc|5yEqs&``N^k)vD+fw(9)9Us)%^}MCG@UpW$P|}wP3!d2$81SHQJaqH%AGL#gyNJp'
    'ZRs;})ynLgUUQ8W>jbUH(xv9yskt(l=8bR--t*z?g!9<q*#78L)DAt8{ggm8nlheOMKp~=)RVCTpmEq%-=;u!)mV5kS<7$x%P<(0'
    'pidS9mQF)8vzP@zK%BL4m;|L}#>Uh-20RnjaSY(j0JR1OEALkIv%g6yjKjj2%pu&?2jvYV{6S}wSfm&Pmq<L|9~DB$t}i6hhv69A'
    'x}Hy%$F^~m%v2FVId)ZnZXZ8GERh?xkW*u>fuWxk6k#!$GfH>_l_fD_0*Y*nc-8^2PjxueGdhVro2+>X=t-`c+1gan@o-(^v>+r{'
    '15=6K7t>jz&4ei_vE3G1M3!4={z3F(fLw7Kt8UndACw;_{lUPC3_H+g>VDXcGr3$`u!L^<4Hz0R6mxPUoC%m(6G$PM79&9!ihI4V'
    'MVR6s9HmHz&59|ohTRb?DG3g3lmP-}&UI@E(4w3e*(L&zB=8#~V|j4p0H9-gHm*Wi9-BhECpE8ZHI%D@UY@l2NiRitcA9l_y;3`<'
    '1~!Wqs&mRMQJ$HZplK;i;bmz*;ZQnM(l8oo6*ME9<+|JRK+K&V&7VjeT6XJoOZCL}L6iEK%-?gGbuc0AY^?_GdXD6=m`xVi2kC9W'
    '@~QDSwJ}g3+3}L3%O;=~b9!)Co3O=4a<UkvO@hTS2^PnAlEX#yXT~xcCZ%9is7S$@sDp@Td9o7NY#U@H#FcOjMuJT<HOwMXI{R!y'
    'LjuOSqt16TvSaj}kDKY=rxN_6aTB=~1h{_^HzovH<?*@N+|0aXYUvLDd~&|1>Ac7n<v6q_rE47<R!S$5f6;!6X#`RrhOyZbeV@cm'
    '3cmxcNy6=}d*`USGJ5)IWgCfhS6<dnG;qgJH`6sU%f8bRlyD|1CX&-^q4i3^4Y<>okRk?J#2u6j`a(0gMv$c{8G{Oa-RMwR>^?;M'
    '1>}4wgVlQ;%nv*>Qgl}XzshK7$xqDP-fY&bAUmkML|KsI_^7se<rZvp&YQq(To-tkXB5{=%k5zMWf@P7+AqVP))p_ZowV9p*52WM'
    'TYI^lA<}U&I2h$aC4-YZJ~=T_o|uyxzwr!oYKt$EL(#VYEILq{O`$Z?P$r2s=c(-j(cpnLgC_Nz#-&1pNyKv^sZ(xZs^u+HUZ+BC'
    '7JjBJD{XwrSlR^nWsax}GfzecmW+t~I)-!jpu1PYlR_nId1p`-k%LCxPPezf#ngaVlA+C2+%}B+7*uh&uanWX_*6yte2kJl#J7GV'
    'gC;l_<R`i3QH%ERMYt<9y6jg7VchCSNnFzWMB7B-H}Cg|2i|s3rQG#&26YBBx8gYRd`Utr0c*M6DY8X$lB&h5Ks&$Ls40_xaiRbh'
    '%GrY%L<*Q6=}o7901A{4Sx~y~eTkVSFi*wKPVe&_%(sJqwYRqM-TsG{yI<|7oEDq6x_9s6al-DOzwBLyKi}^1dBP(`!V{I;MDELr'
    'G(py9{DgU#02b!4A>b!iec*f%xOMY1at)NqI~aR_WWn!Ru9IY-94WnjecRy<8gTLSXTz&TpvRoT<jA1AS2laM-f%eTyZgm012hcq'
    '3K%@=uLL+Q`9~9=s$>>Xo+WEgadmR!x+GI9iI6v~3@4cIWHugnqs~af_`iS4+5hZ{mVGA?hFO^iL$yEp#E~T2qTDA30n=<DW_YG_'
    ';cwgT|F3)RJH1bL4haiHRh|3uj?;VZcJJ2a;h^wAHGuOm4Bggk4A_@>bq)rI<HC?c?>gN#cb)F7D>Ao`mgtCwSj*itD3ca|&hi1X'
    '_#C43BAP!k^_fg_q)$vtUevpJO{GJ!AjyqT1uW@1ZlY4}aIQu3fQzaJ@z}d_dGFp8%w==uvSUu;F{`*fN3i!l(Wmy_&bFE-W)liI'
    '^58?+y>Gwket#KR0P}*;6eM|c=jQ&+E8VYlm5hR4S3l}~dY6Th(Gz`s_nYgoJwe(1&wtbX=!UcR*X`a9pBa^!k$6Dcl{w>c7>X<1'
    'KWz6t-xcyl9^E)z5Jx%0p%L}GfAcEvkkfk;F#gKP7KkRzB-G>%GN#E<xpz=`ep&lKC=Tmgyy`2U9bm7oZ}#rU{CaeJoU)#2DU9Hk'
    '%yebTwGmkOZ}0zwqyneYl9|<R>|%~MF}ss_STi(jHWnGN@cT0!$CH{l*VK@5=eW7v=C%@aw^U-UT{;`U9dvrX!!%i#k||D)U1JHf'
    '=Zk7u1YKw-$3+e1$*_{sac`cIS=i)>arr^!6iTI0MhUm<LVu!K+1Lglf(ntuf|4bi>W7N<)x<*{vbb{@wF*mM_n(Ic;35>`?~)jl'
    '$r!gb_dolpKkq2-bUzWOIf#`Gfn&Y5vl)|MulTgk=DXi-CaMktL9>SC@S(C8=>H+lh#~y_&#xXFezJ0cu%8qPN<Zyn7~*_XjSmmS'
    'fS(fQ)@-3ZlE^h0a!CEfS!+5~w2=eluD1m%;ho#PAO4kO$+vO_#}In~-3U(sRipWD90IbIpEx^?vMOJ8j2w}1N!E<XB2D}L@_z5u'
    'Wi2D7(3ylXPHE^!{lSH{`_VQgChWeyN&1i`g>rosjkp9FEPtX2PA6khkCSTncv|7yUp?#tJPD{&6bY`;Uz{2v0(RK0OM;KeBg587'
    'C+KFuPEydLEO)jBCp6`l3MW$EjiAXHmWA%e*T;w$3v_XV<{C?(W(9DqgnG1#AjLO1*EH3jAgvv!moz2gOxpWl7pO)|dgW^O_jfrb'
    'VU+xGi;~Fpu3sgc4Ad}KDj8w;ObWv{yZdk49f?n)kf44tTE+Yr9TYDj4ye`r=5zQ3SEYVhW#o7?fW1mD7GP9bUOT4B#sLUlv>JO2'
    ')C>Fxr_B$W-5n73TO$BmBD+rm^HVkilSV=t2AnVbG~IskKndF9P^O_O3prQ}%7X+s|FcH0)*#9QTcE)G{A1^D+aHaneXwsP2J{z='
    '^9pPiCiHtSlfS*+y}3ou-}$%Epc`P@!Qx`wBR)CZ#*|P7)$tYDuv_myL!0{_Y!B37`smn63t65PvhD{U!oS(vfA>D-0R_Rg+xzsN'
    '$eN+S#go!t&S3(l?faNa7yEqUs+d}w$9WgNsszYC`d}NR3zvemC+l^bD<O|GC#@Bt3TFDjmA)j2Y0WBEH2LzOrRnERGNy)5C1+`5'
    'A3aB>!nyx+9+mVJO!N@-Un3oFK8g&9gtJYb6JuOvK&?=4-@jfH+&6mF6`m=^JUK{h;UKduK|O`-<$myR)kNYAQ}?tzQGJYPuXdrk'
    'vrSqVKP3(eyHfdZqB$^O)AK4zPtx}iX13)l76XUKYh-_M8tL_ydzgjyy&EE3`UvELsy}%ONwxLH;Hnm7RA+nd{08Rwz|LZqs{Q+V'
    '%58fkaqKwi@L;CQ=Vqp`!|z_}{^{=CH&;jKX#pjO2uA`-V0ZtW??$PW8>i*(R`-kDq;>`|OoB49bp<p;hZ%%~rN|L~=Z)Si5TYON'
    'bZ^`j8SRIw8!A*@cZU3gEyRN<gptql5IUg=;<VRZX`23$Brob9yCU*g2z9!*eQST~dQv7p18S7Y8mueiX3*i#@*swGB5P%D=f>Xd'
    'W#skl7H6ye<9&W1)+!0KUt)BTtX)S=V5ah%TcpwgI&6YrUfid74>~SNPSEz3Ole<P@+#-a398LsJS6PU7vO8z*}uK>VMK(e!?9_4'
    'fL1V7hBve+MasiAbv~fwQneC+#)d?j58NSaCDx(DruuZqnCL?63x2q=Wfj$Bp&WJTK30fZatEc`6hl-pCnlTnx=1VJt>XPa7bc_i'
    'yfB$q$(Cx##`vg4IA!a7S#&(5S<9xYK`2{?QmiCdU#_F;F9~fG+~3bMGeY{YcVwFy&|ly$WQ6905t>l!G^fiEek?~glc;ciH8;^Q'
    'uDUhIIo_uqHfjEcdY@F=DEcHt6g|nr8dmr@5kj6^^q@{;;k%8P2ga@aLQwTAf6Lxq?{)87?c=~1=pX9CIWN-Yf!1&XUPzi*jZ0gG'
    'Cw!7)`hhJ4+1@D%-qL70Xc_12#zQaRSUtXcYnzwC1vSJg$ouc_{ooX)db?Nlb}pj~#TE3<2jY4cr}xdjfbn>xcjunk&iwGUxH^Ki'
    'y}!BQbbs@)@(~VLh)vmRuEmBFR*c)$7u@6(`e7}@!bmfhNOXHVlm#q#?LzR{`Xx|!;08fgC%0UmE(#4+UN&;LHkPHosb9YyN-N|x'
    'pvkUU!AqU)eBppC<8*(x()$6}^6O2x^K(dgp;Mw!@vLTgH=&suTVSa<`&X~_uD^X~_<noEm79cWOy~k2@~+>x8F?~Ainsw93{H+D'
    'U(b}WX)#36u~Z!tC$^gNqbfRmRGmIL&gjPe;kO@1^Em}{NNIljM6Kt5TLc7{_Js)YfByc?SJsvi7^}UT!?y`WSc-5Qe;mCEA@|p*'
    'qFbhx$$O=$yuvRQXnh&3S*hb)hH6D`pW>GXRjCk(5!5LxHj*lZ1^;epl-gE$Xety!9HKs{M*j|~6Sfson?|Td(c1kPeXwIzn}5PF'
    'OVe<`ZkNH<)VAd7e7=~^A83zDUy8})as4VR0O;p5)=%=F?0nh%!)5Yv#C$2Ywo&=wkOAIX-W8kW;w1sN_XkXdDuS5wjcfe6xAS%H'
    'y<2u{NpomOgSGmIlOiLAI&5wBZr)AWJtwk0&AEnU$b%s6L1Pkb?2_#6yHU^FBl6vg&HChB`jO%Z63s!;#>jzE(E-$cgwzk18oVfO'
    '<{T`I`qus#7{IPA8e@1y<s;!2?IlL?Fy_FM;Rdn0PlqnxqsvOQwkC?ngSl5@7epR>!<~doJo<B>8<mO*mnO3!UIQ7CF(w;uGYKbk'
    'bl0lTw{O1Pz4Zn9WWU-GO`8tt#9&4!f>xkt58bRf?qExPg))PDwhje}-0Qx7e}KFDz#&i))5I`pnWdVxzy^i<3~u5t_hfhCO*De`'
    'DXW#j<e{1oloRqKp(#o@FtjTNlQvAD(Z$UJtI610>hYC^92!;_EDHDCn;o{}tG8jcV6n*oT1eXLHyWaG;UFHt{IZGf)V77g8ze(j'
    '^^ueqYLHv+ugcgb8T(DAekzZ-ufrWve)70%8Y$98N8F0{F;t;}VGGI8#S!EI`hGJh)V6zb%aW3Kqpnh}VhfWJl(CJw<PnG*9yX>?'
    '=#7OZ`vueq8ZB>#W1I&~fcZR@g7?CyAe<nSAABjOSG`sVbIK3y65b@f(hg+Oa&(;4YW?`<p~dM~p~YICo<`S)8PkhzUX4ny1tx+#'
    '$RW=$M+XZgHnjr{d}^pE)z9kFdT~JG?;(-1zvxJ`=Il-z5j}@6<qj&(Vm94_1Sz5b6YEMW@H*zlq9N)VM5B@9VMo!lqLAd6GBZjj'
    'j9%Z?REF1I<HY;P+Q(s?X|bRM#_>>L3-UbE-zSjuU3qRv-pd}Hozhunz<i5N#c5Nk8mu+&o}ibXc~1E9KH7BPfg<KUM>U+bT>2;n'
    'i7OY?rr10V$lL6GagU?2Z`|ws6Z!!DUFhA9Ls3%n>6ZA%6GJR;0latF*?;FdyjA|Q%MMDrn_K%IZ{pt0{`D{S{%uQLGyj#?;(1s)'
    'd~f%L)Bh+#>w(TOfHB|u=ePTug={_GSp(eS0*omRGP!~0{8re0&=U>%Q4I3P8%;cfvlv3V;|p{4KmUEKjaP+~I2?RFn?`P@_z~I`'
    '9<+M^<4iy9k!S<zM?U(WqaEDHuoE0D{rJW~JVGO%-uT=5U!x-4ee+iD&UW|PO>4sRIZ>o?KcU#=d`*#O{OKjSVA<ho1I`|u%i|Ud'
    '=Lvwv@u@rsYp%9%s1qk2T~T;$e!chY{Yb1F7-M;E`LI~`J3eVoVZ_o98qVG~JMfa7DI^DFJbQe{`ryO*`7IjOJHN%bz5m|j?w{_)'
    'g5qpisU7Z9_Sz^@Y$dL;qm0*84Cn?kPe(=Q0tq<aI{(md`0ZusJ?h=r-2dd)Lk`XLWtf(*9R{<@_z))7Rg)8A@~kwc&FOo81|FBC'
    'vyTo^D9kvOpia7GSysTK%;6Et81UwaF#*jum96d@;VW8Red*LQr%PwfHadQ_n9q2PBB?Sh5AR`V1|d8GqrmU;0sK@aIp76GA>;Ls'
    '#WTkHa~Y8V7>d8L<gGi)?s?B~9R`X9V<U%G+i;<uAyk~ZAKj+FYJ%f{ssN&$^@)3^#(++McQ~y#uraBg;oYPyf7Qh}ymJ{BEEv4q'
    'X{8LR5q%Va;O90n+`9tz4#-zuSDovAe_3{}cjJC<=QkO=n+rJ9>LGt5xbnN+(`SOl-!6aFc0w2ezwJ;PN8;Vw`{pfDst5vy>QY>J'
    '_s*3gQ3qYjj)2z-wS95@Y}u;?Ee|Y*s@Byy_gr>woV!<Fp{s*L@BaL@>fPtNc9-yt-ihadkMMHQ&?!Uv2q@R53xM(WSD-#`+Fb74'
    'y4TzK(i|l~xV_R~^wH+2=%cjkhw8iPz=Ytwl@<&uUI-lTME9M`T^NYZL0h?TKjZBEu-&_JLoEI_OX@`l3%j&>gGFy{aygwIKXre#'
    '0yezY4v~KaS~f{=1aDtPk{Ix5n0I~$a?T_RbopYFLJ?@H5*p!BfMcep!zDy~h9b|ToSg2Ohbv41b^da%_vyc8(0AV3y<*dYK2m$~'
    'yWZDVJz!ekUxx04!AjG?ONLikO19WN?|r@_Bsu3|pvVzw1zld)|1W=t^&d<bzX9@~zUW2_q53$*eQbHlenacx`=2Q;e(T2G&KqD#'
    '?R|6A!99idZo`EA<W_I%F30kVmo}@%tMOD$s%cFLMkaJtLY$IFkmX=G>_0P@EI<r|+52=8<~D6RnN4lmWC0<Gmy8BL9B9$Q0}c9w'
    '(Z9pgSw#7)$TlsezF$k6HN7{#&!9%ZuME1p`8{6-DL(35|2Zn5jUcGjz0g5lBTRxizQbl>-M_c%;HY1r$a{QZkR-z?Vky>T?;>4z'
    'R$&o=Kv~?WK39Pum$Y8aa4#z>?L^MFd9C}!F7v}1?<TN-{LTX}iX_SK3WiQCd9v>@G0xp2?<Rtb%kQx6SES&>WH_ovc*7;X4;l?R'
    '(4smw%bi2#P*U%}Q0TsQmwLDN^}TrS)OVI^qKMHu-&+hEgpbm!>HptfyKUDV#_q=-BjbL1i()B1zTbW8+WuRYiG8sFOT>pOA>MAs'
    'D=`plMel1HIksx9z;mLLe)0(ZAg1&6t0-6EBltr!Z=)iX5Chmz_Z*ODO-wZAh5d!s{?)7d?}_6dW}kaMSS*WoZ=aVdG8%BU{3-|y'
    's=0z5yM$qU?*}yE;=>ocH>Ti91(Z$%7CN*T0e^<5T*Suhk6-qF*zLW0n`2;kMcM+Rh{q10TS`=WWs&+(ZMkcP`V{I@t{`-#HQLQj'
    'kSy<9?fveWJx=l^6y5o_d-JN<sTWuuM3DB>;+nK{{BRX)18q*hL}J2Mz0hwZEFA@*|CI5D^FWgky(^yqD2Z_j6&Ff=k_I`knJ^Uc'
    'd-PepG~S4xhQ8oA*m{V~lLP_fA0<eVzKg5o?(YyT_Eu~2iY+DasNf0^%PFrDc-q*Blt8{RF(QM|qS~0Pjx~scVY{`t|IT-yD17)E'
    'Fo*2nqmQg8i0{UV2r^{Viwq9cQ0UZJ!Ln1sYqTlhT`OVQ!4k}--|gP!U(h9rI+~WviQ1N0<(<p&SiM1#%1YP{mWBQ=kDe)ZINQMc'
    'J*9brw<Esx;*&2td%A>)F)`A*sP?J)oO42y<&mX+h1G^7-_45w)uam!I&MVN7bl1M6}I3~+;q{}STh5ep`h3ZG+@R8o*AGBU&fK>'
    'AGM6676HgyFcx<#u#-{5q?io~9!4b5k;N#+0^QCYJ=@q&w}v)bLCvpwr8T}_mM)zY_rRW1w~~rNs?yJ%{Rear2(Co4nXKm5RwwXo'
    'aZ&o@*`t8Laq(2d`=!(K#uc@-mKQEP18t-z#jLzf9u0T0tiePUCxn65GGt-m4{_=kf8q{)h(F}^3I4|VWU&`J8yR%4(2uH%87T1$'
    'UV^RMt<XlzZ(#T{-5>#vSiOc0-{=)>ubf^fgC!M;N|-tU|56NrSADWwgpPPQKrEFe5TPf^0!DQ=Y@cqgRM)W#QG!PZU5!P&w3;7('
    '0<;eW2Aq0{KEmUMycM?&Ry~diJhxlxNGg0P{rA%^y_jp_ZKJ6=j70r(J7~F!9$wh`eA`=2!GNXHmo8}ppJ)Dr!4!%0!;<w?ziwBS'
    'N#{Tve%7rlrOuZYI({vMt)Dr6u2d?mG@uYz8`ZRYCo92kx{r0ELXlctx<fc?&6zhBhamEpBe07`f5NCg8R|1C2@PPDb;2Z#kQ~(v'
    '_AjV=xi#RS6v|rM_;B{V{Z7V5QW7-f0sQnGkiTM61jP~o<Lh=$V|Ga<i`+@X;d#DM3sT}HQiXmyfH?v93wFlaaB<jE>0CQ_{`5<y'
    '31fI7#Wj`B6!K}kI&v;I=U0gcK;<LYIl2caJmXi-rOn4uhxij1r=mDk&4-#>54{ZW^Q)qiz9*0KOP1P*cw#LqnQhE7B5NUEm|~2#'
    'dYO+(2~6yA^0ih{Vrmyv?+Lf4eAE@YhV~_I;cN6Z5qYzOYEum2T4)V&BWNwVb^jl|RH(}?F}UHSOC;`K#D5;Fd99~GisJaU{N+>{'
    'O3S<6Q)6d9$$b3W*di>ik3$9XTP}0t<b098+8@uJ4Uf|YhsA0laz77(kT8_Is9|k@l1=DP+-emid#VA<<c2{bEu{@zbr+Ui0E01y'
    'w>RW7(c9w<nj}1h#UL~m^67Tq(uLWSR8k~6JPxZv1OD0D**@an!olqb+EHx}hJiqwh(H(_4COI!hKSh==@i?}mwP+cy4S7=mwuc?'
    '3~V`Eq+T)8d-YP^3(>3oDgyE9#x3+vUz3zB2>iuH3d&H>M<%*m?d;K-f05is;&#uoN5?5QO9rn=f~Tqcqwqkt)PR6pW|guLqSNvJ'
    'NM+$`8tX>sg3lfm`Iq4}=lun<VTle&XJo?ivquZ^a$ss069}K;tjc)YhTi_;^Dq%E7U$qUC~@&Lr+GemH1E)jzj&MAv3x#14n;AQ'
    '@M+9Ytt!LVze-u+(H~Fv18JV5^z)!Miue|i{Lw}8m|Ixf)Bg05U#|kS((@qIad#LL`4rw;4g_p@%K>swrZAV!+hd0ma;b)xd<HMl'
    '&sseQS}BpKB7~JMpVn5q<&st?9GlLkK?SRn!bhj`+MHiL`T8TB<&Ez5o6aL0_`cEGz4ChT_2_pZT2JE@9|y+E6dyKrX;|8EO=z`K'
    '<1kP2z=_9Mxsvh*Fi$8H<M}q9$cYvw!MPMh64DZyBRvVFLv;m&L(0vRVMyHL66rD_oyqf>J@&+a<eJVCW7euJ@;9CbT~nKPtm=@-'
    ';NYhs{zFPo+bz=rNNkZR>Fm*yDk)m@DY8sX>JL!?O~g|f8RlJ-CvjQp!xnf(L_g^ZYXPQ~C)6^QaS5ngx};um8+?xf_c<&{{qPKy'
    'qV*NwFylz|FDDA=`kkfrgv>y8jogJ$scIKMRpTu;Xy8I_?Xkz;pPXMkqOXG&Xsv&~TH<dE6Ldoi9dzIwzu?*IpklOPb=)BFV~=T%'
    'rx_*gnLx9pe;Lrd1Tchx-8$*d*e?A*{mFamu_Ms~U65m7K;KI3)`}<L5&H{f<UhtzW-6&hKGKd=8?|<G8I+5cIa{K`IGDclcem{2'
    'N^38!c6KxkKCDDb7wG(A-Fj;M`D!XLS*<1vIa+CGb(xY?t4SmnP%$B)t5gY&Aj+369pT2|2bE2;RN_e`WJ5`#tE}AOfkYU_at!4C'
    'k#g>yJxY8p?gWszXPJ8lb?Y7Tndpo|BN?mAI;K@yDxTcaR?e1wx(xAAJc%X7Z=|%fM#$<`E)rubwrK-8SN9r=?WJsiCo_@JZ#2Bt'
    'PhWZA=cU&v5u}KVS+Ej9$|#s}YvGX&wST;@A<_egq9@AmiP||s1<vKX#>R=U@&e}5-rPwX8#4gob)uP6{WKcrvQ>MXBwbrl5Guj?'
    '*kd6GMgCV%K*(CIL#ty+`#P_EltI*0E>NQgQxvQha^yV#y{MW_s>cV~qCt{Nf6kYK!u|+37_rfKq?1ShSi?A|pVlx;`~a$!8nynF'
    '^dwAF)kqfsFsw0F9p7-qKn)^XH)L1~M{E7ZU*Uu5py=`O0{1JexPx;|*gU|&AtJTl>%6$&$af-QSTkHiFK(*@t}#)%^FQg2FzKa8'
    'W%4G@V6~(r@SL%%**s>fVg{%ARr$x{wfJQF_zg8|ea~kYL!wA6m<UL1G{hsNzcOcNYz)*fv4f9+c~0!d8UwMoYf?X=ATs}*uM`QB'
    'Pu6Sn6Q@J@3pv9nh?ep(yhRzwWbdLJ^qag^ymduZi}GZ?x2@I-Ta0mcBT6O_GEp1Y)qsp3E=4<Wg~80--Wj&0>WlAywI^Cq9(?KH'
    '^vO!0=a-o9Q)JYoXQ?`M?*J2D?%w&eAisU}isWm#eDk`UPF#x*yRLvfSB<YNN9a9hF;BKy?t0D->2HeO!g2xqKO%pd(m-j2G{}29'
    'S4Ng*Vzn@|P-zFqu8O`os_mFTAoK`Q`bqoOO@fp1Wl=X8L@V%6;t_?i)zn&P0Y3uSpv0w1y!_|S$t6u15d@A=<E?<mO@4+6f38H>'
    '&POy~4yvGz(?@=bU49;&3t+XT=xF{=Y3ENugaM&C=EzF<+gDq)vLdE)6q@*RKWyjRDi)BDaB`s@3Q3-Vc?h8RfS?XYct~tmy5Jt5'
    '(W~rH4}hDVyx{@BXt^975Sh`5#Einy2YE#b2{f@(CXDEVnx>ZS5!Ytovd88~U8o2Szo2{pIs6JU^^Ey~^=Kvmn($!RYI-NmOt+2K'
    'A-2PXynr0xEc83h?vLx8o;rdS8@fV9;4aQ}D~fN(b$N&gO;D3)RWVhhn25B#qt24HW#hqAj8O%n<HTJH1N;ycqQdFYpC4m~dq-f)'
    'k)Vw_<K)sRJzYABYsUi>xA)_8gZ!f~{4h>2l(`5?niahMYYCGq1wd2kDEM!PMm7*DZn}k63F3|eUzHX2yBPa_kq+fnDy&7ByU8a>'
    '6CxiydsFqj<*|ecPZaX`bTM!E$YaB=-A|V`G)QgV<?K<qxQ>;<{-CTou?B$K+u0rl%)H+&0hTBrlpe%!3^#goRd8?%#x-|l1Mmp|'
    'J~|9X^TMh$Z_VWR96<t(V>)g)I0tQmZ?-Z~1tUJ8sSUi5%e=KqSk!30>3Cqt*N2ZQpRhBV*7iy?_kVggFzq~A!oZqL3^dyR{OTyI'
    '7oDLy)L@!-|0LigH;p5X8-b0ji+d8ls$h*0xpq$~N275_?CjB^z6WI1OzROGe4*ki+C_@<n#f_v1agVwO;i@%7#+E=;<eT}S$oiW'
    'vR;R-<me*7C`zMTS}1D^1z$r!^NMeD%#>A(58gXi!Zs}K=+lb0NHA)uSz2f&HKh)aG<nNGw!jMmw;EZ1og@oTML@90dg+q(Knu$e'
    '-AdIqnxdE5o`G!AwhhpABh@bX%><^^NPwqnb~-G4Z^F@6JL&EixNl+9mJ4Vi3SzN0kGs#?rTDCuDus`OgIf;FbMnwM?&mT;8=NLM'
    'VC)I=03_`g;simnj`lK3(SF-Jf2sprgT|A@z|wVOY%+=+PT|+ki$^XFv5Es+t$~bJcbg#?_}cz!3ch3&Ht8`~5%Q9rqPWz##a>KF'
    '#Q)4kyQycutW6n@=n*-t+$RE1W;!nv9@TqjeLmVmVjmC2KuPmg_BT_Q5{QX7K2QmtU4;SrIfeauEn2OS5>0o7PW#}%bk6D&n>Q%S'
    '8xaB;-~MoVz0qFsLO(p2tKbo%I@IB_gOy;hL6Ht8b8cBO)5a+1@FdpoiH%t&kr!fIupt^$oSM+&svr7gzwWo!IWL54R--{uV?#Q^'
    '$Hi7CGe9z7xm%GS*9Bf*X%(vxNuS3aJD8w~f%-2LRW>61_lp5|{AEHTrs*jekA=&}SMk~=FbC*DD<xhuA7(y74^SU^s%^kUA|+ak'
    'BK2Q5zs^K}&dnp|u4y8szrvwi{$(l~YdLR}sw(4<UAq~OA@Co6MJ;<RcRn~6uz?ok5HNgmSlV`Q54%Wgm~Lj>Drdq^MdUwTNFTzy'
    '&~D#K(E2F2IOoGkwo>)N6nQ^!-)-w{aZytD+LyG47G2!M-AU%C4Z}HKf#Lr-+XJycPiZHprlEk?{Lnw+@sX7D$jWHF0v<2}yVx`='
    'a3}k%H=>zn#4SZP*mYvaA2A*e%T94+(1d$f1~Y)b(3lqnej;{Aj_^k3Xsif>V4`LYRczWzmv}!pZbnqD;<{-Qn+1`{%#YekZ0W?K'
    'G^bsV7fCL^T1x7}yv~0VUT<=r_FiW@dM)DdOZtP{BEMK#xOjwi1z5eb*xn41G3k@g8+9|^!TKX{iuXu<iS<eA(T~)h*p+~z_9;m='
    'sSeS5U3?|tO)I%pNbkNt-{iLqYe9@I<m(Lf-<Y@P4R?YXm)*@D40c#)1@$`U#=$Sq?CF%fC3n@Q*w}D62=I7ori`X}QKWtp(Wx7;'
    'Fe|NZJR(fR(qI>m%sZCmc*@Aka9b_4Sw^F=CN|(u*f8Xhx`<C`5KiAEXg*$3-NR>8j<J3J>gpms382qH6hRQ>RQ#M47ltXLhLDPL'
    'h^6PTsIi&PLKq09%t=Wr5m4i{szal+u@H0Gi|(=~GnsMvOl@ZoiQ6AmS%s`&IRhLI6u&=!)*y8Sfdp08?PQh+Bn+6&)DJya8mpwW'
    '9$>$QQUeRcr~x?8`<V6_YZHs<ZHn`6Lz@-ljFwdrP4#t{{u)C^RMato#dB!f{zU^1aYz#IfDbzRohUCnD-K^`$eP0?xc!vX2zq*7'
    '#60~#H?EUT7&7moiR$@a1Z2+#N$6(r;u`*H4VygknbiFGKu5qOF&7TSL6kE`&u{oy@j>wLnKKxF^YOdtgyBbj<O7Jv&tcPZ&m(mj'
    '>2n!bP~NMUSWu8rl>Y5)b=xB4ZqX{B^gfNXFtmjx%eiw(Vx-Q{RVSHR<6PQ|bSRH9-OEO&DLFB`(<x5i=OZUqt)b|p)4rUJLLD3@'
    'HZ-D&J~}Ph+#5PLT+AFBOoZix%apuQ7LZqZy65Gt;c<%Xj-kTk#l|6uWc?$SPDe5xwJMa)B9J8}!BvvO#|fv$7dW}Nye5+PgwE)w'
    'O<PJpcvSkw!E6`T&>F`FG~pPTOMf3#$ks^|nshg)aw=$7q!u#9-LUG~SHrJBOpk1(jK7q;XH|LHF!N@^Vc!#&fLgqe)4g|<Qts^F'
    'Uah)L6E7>>{MzZ=yi13?MPT_g?M7XWW@9$OC47TVKI^SU?me}p!|VWM0naj?Hp~73KVWh0$~+a!)m>O2bQ*~FEu>CFs0jWlUGi13'
    '5dr1lm-I!)h02z=28SQ5mKIjI&63e-`qHJuVl>w6@KwLPl)}N0$IW06sC=5S)f$>lpc0QD6%}lOY+!jr<ynAe+zr{~R};KSeiaWi'
    'o1!45Mw#<kaID}W9wQA4osV$0d(A7K_uB)DrK8glAWAH^j>UgE=iRu6x3l)=Jm=}9R<P{J+XQax(h*!bj4#rdk^s{->jiaApOS~v'
    'V|ZV>B);_N7XljKsaDcg8#UzgQ*j4(sbxad9$`5EK|z`vo{Y9Dmh`IWBre&o0mf&M{?*4#0DqZTAQWyUy}+`2@kx|;4HsRmVQGTl'
    'CyXbpweo`FDE3sl#>2YjSR9BjdoNhlGZgkE4>fi##~;Hp`E&5U9Gz~Y<0#td7o0CyCs(O*8c1ioC!J!x4|@jZPreQv`nA*h=l7WB'
    '@O0@T9Rjv-_9$>I_LHTzauVfUFTO6rM?{Rgd2I&qHN}2W#iAo2@^OU(W@xp77Ez<m9Ma|sh1q<uRYbkl%TY~Kgi{#vdSiG0jl0g?'
    '_g68tIr459Qzi|j?7TQIuVX>NCY6p(-VaAbKLT?r7GAZXEq@$;-@S9S`_b+AalfUNTCMJ-Ty@s)OfHvm&*eg#bvQ{lRK|sQyPQgA'
    'b5q9Q<CTVgVa2XZlhSL$+jEA^PB6qhktuP+JOi4LCR)Mz_dpwvSV{0u#!?GJ^>lPTe^Ni8DFK|3%>Y^q`<z$<gl#Fab%b=Tk@GQ<'
    '7jk>=ySqRzr~Bs}ytANp`*Qb(O`#p>sTgl}|NJ(NK==ApKAuQv4k<m!6-;URE#?>kxq6dA`1y8hk?L^&lV5k=|IDb2`2{f_$S1$1'
    'M1s5BH@CE`f;7Fg(lY&?Xzi^xWah*_{~N{*#&hr4^*OPf%8{Zn&H$q!huzat*I}0K?|SduMWv<t$E!-*Xz(~I9HvLPvbp!&4yuo`'
    '$9H#opWK5N30dFt?)x?B%$s++H?LCA<D0u68?YWOU2lFbND}2yvr(w5v{gDX5S3rkAaRy6JUvDfPpXF-jg&C$3+g$w63_K@dk7F8'
    '8@JMBZ4Iu2iL5B0j7Ff|%|GB(8Jz!WU~Nno#Tfu;-0oi%VhH(-S8mK6inNQeNLe8C>`(|wC1C2^d|SrrMVX!kVx!U?6*(UC=2q|4'
    'rWuTQ3-71>Qsp#aI#Wg^8z5)DF+9uXRk%|M^TlM=G|6$H)Zup-zOAE(i%&)d+{*MZ7>Fx!ZD3}Y(@U73Cd#UT(HD4?M@d~k%i7fi'
    'OsxZOO0SD68qE9QU~bTs#^sZEbcIgVt;yqbd{E~?j<G7O<z!kZ8Fw!X{(4<($%N7eS$EqnxJ?pxs#01&<EsL~k||SVD;W)1+Bl_W'
    '^iEvYK57@^7vFufBX4C%?smLczGSygi$iXMdG}+TyypXhyvYP19$<1VOHz9BXmTQQf+m+Pskh>q-T^qv%v_rZ*ViPGNJl-6g>t_A'
    'J;z1e;H$^TcwxnDdR1~b>gi6NIDYc~e5A9HN?$s2_UyT{@Sn(i0{=bom<&S@3#`bQ6}i6@Bvcbld5h0pY^Fp@0K<ps@aHxDPr}lO'
    'Kxw%srPfEc#bKO?VIsm~y2dYdZ8At~9y;qpcN6#H6G|9Hf&G*-j6(Sp-kc@XkRD8|kq|u}*odAF08vfmaD+hu+R>HA{kTn~FdJoB'
    'M(WfVq~Ey*rE{dvU5G_|OOYsUBf5~GE1R?xVb!fi21$y)3L$?+iua5m2{YR4%jko8F7jJl$RYKV)y>G|BC(#sgtXX=sOgJn8UZ%x'
    'OP8XTSO<oQznB)Z$2UcC$5=5nSLriGMn`@K`H9o2$(*T_B+?b#p){va37JnA%c$JK@~2jg({^$mOiJL%KeQ5BT1CpDsbyKzp0I+n'
    'z|@)-VCE>Zzh{s#z&n>N$zPgYFRH|e%m(Mh1S1p)pKx9v^lB@03|2^8(0GQ@#WBS#TR`M47OH!XbFF>_8tU~cPWKuqd5?3Z_Q&b!'
    'h26{DTVF=EL!y38mKo7Z*$C=%PxswFp>2lO8GU*!Bh_ZQ7Iv3b7Ak346EY=&(8qRB<BQr5rUY8olz@2`|11VU)d9hpp__N!*p}}x'
    'w>i8PHuwGq+jtGY^<52|ZfmH_)=5@}k?Ok#pYYf9t163|=3h36@*viT2}#)@GHEp3u|p$b9otogicC!n0__vL)rUF&BhvfiJCz|@'
    'Cx@_9`sRZMV&<gK*A}bGQRg*F=+<q`g&`Uch74e~y-AD3KfjIYvdXZ$_w^3y&UWJE0SqBbobEUOF0H6<wgq~aeDzQF<!fOBZDLmC'
    'grNh_@N5vA4WGSlze}>5EECAWO4&d6NOk#ims@=28X7^|;qIToX!!HL%N$~Tj3WzfU&|;;F#E=4H02y};au&#^BZaNu-!x}vjut-'
    'i-~glMrmx7?L;#xg6MQVxF-4G59DUWti{4k(vFUEnkCJ=Li6|56**!&A-~z`{{FthhL>e;MJ5*V;GgdH?r$^T$R|efmE>O}fyu7`'
    'LxU16QaFVMLrIj$6PL`!+7=AE>VPWmJK~_D+Kmx0t)-3(hUG+?7|=?;HZt1TVd<r}{q!%3x_T@KU!Dfb3%aBR1;!tfEx!T_yHHCU'
    'QWuJJ^C87soQt#*iW*UFeA$dTF|Llm>6gloLlEZAn>;XYy`e4zGd=41ZjVf9veIam#Bu%MCy>=4uLw(#KsE^K%CAQHR^&RPHng%A'
    '!V(szF0Yjq48vRY_ly>OZ@37buqkp5>~!9zv!kI)oeN=xPR(M5)=JRw;4dD*E$Xq+8-wGE4t5~?p&bW*c!$9Ug@jvYo$c=%@u_eM'
    'CeGoeLHmDW_D6B?zXj_fqJ!9;1Nn!r{OE}R9!gq(hmjQE;iLrUcjh5BO`>l}>DkQO0W?<zWvhti0>pZJk|5Mh65tUHP6Dt{GSXMo'
    '{03+vFJKT7XDhI|`~sCfBWj<^G+SQHzgWV;gNVn)j-NgHg4cEvPP3}aLo(Np!ijgo2BqK_LEs|iCY&YUd)&?*Js#$Wx%JbXqlnEu'
    'r+_7G$Fy$HvFzwX>c%Lvl7o-%qktIc_!x=Y(dEJ>h?;oMsd4qdQqL_7h06BtlTel-yWnp;<dO$X&t^7ou##a9jsrrS@-LW#>bvf@'
    'mr1Lo)6SH@hqF_#>aW6qMri&;aoT!lZiR%L1j=!wyCy5VP7Mz+<#I+0mUt&{SKy<#G=7osA3Q3Jn~DXdrF=dIlfzlUt%;OdMxbek'
    'ne5xbzl9SuBQPsR9qS*+Mhs*Gh;fy)neIyFD1`OCfB$^G=R7@6Ka4Kw_oYKexqx*8I!Od!AemR6i}HT8q<BT#sjmBwi4G%$08>dj'
    'Ffh98Toy=_SiE5`qkg&I;Nf88N!`fs*BI&9?`VAGS_vl<&wJ~9H&Djo*c1=5`jd2ima{acRR;knapF;P9HR9$3YoB6j7aMq`qrTP'
    '^pzzqP;Jp~yb?5_Oo1|C^H)18<-<QXBHcF_fa;766;<iujvTp=Q+saevrb?cYp<2NbV-+WT51@r44*ER2dgk=8N~^bDSQ05b}sj@'
    'f*pipbO+|+Qpi8PK>dapZ1@rZinv%(FjAzls7ys096WE$PeeF9()tq@rwJNYzidW>H8DI2+lnvhg(<omZ^#l(dec*UOiy3Bk$Liu'
    'YVq`x>7oVHlKh)MCCj#nO+K;J>FMDkwu+Xq6f0@9T<FJFQHmzuoG2>gd?~iuz|Bia2j|lf_eu~z`a=3bPQRoiN}?!RH+0bqeok9q'
    'b$r8vb+rkj7jI7N;uvkJTN1QOD@2w!?J@?2*mrahy#vn>jO+UK-QMr6Qgj!o5Z_#Jy1zj$;wHubn88~xq5f=49y-1M*kfKjV)eBC'
    'AozZbFU(eFX8L6D>aXL+c#>03$um|qbDHCmJd#B8I3Fh$meEWH;ABe;)LB@)Wp2BmuJaIojr&7lEI~n-+PxkGLrd);GPh_OVpJ_{'
    'ex~?r4I%(gos@RL@%iYg5qL0;#`2P^&ckkq5b%z?2ZSs4yAniA8!G|M@p%o8SmGybPU-VU7L4Agf=m;-yXXvW42nx%j8`Sj$1AUN'
    'DdsoS`9-4~V;ccaLc^@E7EN4XX^>RHBQJ8WPe%Hea5~dP$iHUSwfJ%wmofJGMhAO%hw?b5y_61c!C_*CmtIev_m6ZUL^f!5IBdEN'
    'S&oiBU?FNzZgf-9T<y)zFiHZeiF=|4W>y*~og#ck0AX5634StGqcTz@R%Qb^$BbmT=@FV6)iUZQiV~#VKwpL_jT+E;f-_`fcgGP!'
    'Ch1nGasz&Ozjy1hOvFfWbXU4}ce{VOJIMDZ9T&&vlXZiBIUvp6U0Ctkk<;a&xq0-NHgcx%<by-WJfYljS|GTViyAL(kJ8}dzSXz4'
    '#R+<OZTpGl0&Z)4vuk;Mq*M0x2acSgUUefH9AWCKU~97R1vnDOk4WK7S<ygF;Fc_BLo-^+D&SB~LeVdh2a6-yLUUu`1WzdaOJuM)'
    '(ms&)8$^kcp=vzoG9ErVF~$&+Alnc<W{}4p=^*Vl9w(@JqRj(><Qz(mbLu97*1dIQ|NXm>X%vAPS*i_pu<9qxMsuGg&luZLIb_cC'
    'QB@uqm(%e89vV%+os`*9c?qMfMa-(td>G9Eo!u~7VzwMyM1G6C_bX@?V{32lpkR@O-gn!*e}3Cx#*Z@gOa6~}RHO9e41@JpZSr)#'
    'xFs|2bLL3_D(2AKc=Vyom?Zv|o3=s&|Njtw54_tYmUi7c(Bfe7xB~xxF7)^&&ViH89yE>hVKy!k;Ajc+54ulv;4U5{h4n!<nv%Mf'
    '#7cem$gmuTa}kC-K=)mr&gK`UhHs4}I%E_G)Xt@2=E3|jdX$Bpx=uOfRGZoC{2~2FiD(}J@00>GR+zH(fGCZz{CuL6A8!1seBH^O'
    '#+XmY8RU_1`uSw~cx6WL$P6R(0bMdt$l)6|x^Lc<k#I@Q8S4s*BM!L%=~$0Af(QCLe7f_2xQ^9u-X!@?qMg~e%SFT|$2=tJ?l<L9'
    '5m%68WR}Mbm84R?RYZmuMXB#f(H*|8#Dj{=IW00<$EUPieZ)Y687imY(!tUh88M(;FU+?i6B7Dm#h6h~99?Omn<ZEY>0V+pf9>BX'
    'a^NBC`TtnK2Ypn7!C?Bhz4Q5EK0i#l5`d@qKBc7G&IbYWvNp0KrZ_%WZsTDH=)%O>C9}`A2-99h@@(mWe*^OpA5$aeFmhS2=A(=y'
    'mP<w6F{;`9TGsi#c`ReIJaJJ&+di6;moC|9GPQL;UOpSoJsVBZtX4m?GSME21@*xcO^*a@06X>rxse&4%J++y(WRj<`l7Cmz*f(4'
    'h`+r=jWj2I1~!u0NUkb{ZJ0x8n(mX0>JU5k%$Gi_;<S5DDO!-0oSCJZm=4t5z9*(<%3-aHNMSKQI<4Zn`@H4*_wDxie%<C{MZ>#I'
    '2Px-A9_D_%9x6MN1BXEVJ{m<MN2|PsCtw-+!VDZ;Bw)OkUzO)6wM4yI6|th5d2ckSq6-WesVS~?9WFuzr#Naf`z4fDYocsJW>OhM'
    'Q;+kN#Fl3b#wem_z>0!*yy?f_;wKps*A_EM$RfC+A}^3JPjvi<W~>d}6Mdl3v?6X3u##*OAt^G;I0>y7iDS>G5y^-t=~ts%S{Nr{'
    '1S{#6q+8<xW$A`=dt61c;{No6YyTc}xD&Ra-q5dvclJO3P4}Z4@)lQpKTxRj_O_s&V^818M54v^FpbSd>%IbeQ?t*8rW}mqy~U&r'
    '#Xft7*5)A(dD?!Fym9E*#nir`mV$l+@652_5_k08p{ovYhMM_-qzR}3xvjGwgU#fJ+J9{uR10yClPn$W829^@u!U>^^Ao}N!vGkU'
    '0wfB1=}7#0Nc%%Bpb4T$+`^-Mp{V(!`*@NiD3=8Jmkc5e3IH$7awFATyw&G5abfxBtM)K!-m0nOUxNP6S7{#16i{x!WuUaX=qXi}'
    'a#1z(AXjPTTb5rm2k6yLKy%Y(m8!(+-=$01i|88pPUOdmEK1S0`3N)4&-Bf|sEb;oYu)JPF+F#8bg!Xy>Bb4!`sgjb|Bi$At$r)7'
    '0(bUyzV5wu>xd(-gr&FQBrGh0s>fMr&9HaT>HhE~W<LAF)xjtNT`VMZY(98jwre0oM|^iaqm#ALp(d6!y%`&xwZD4A0{X*Ml(E<+'
    'fm>E#Cj0c}mw2SsxTtr-6f_5s_{I&#Fw}It^etUE`gCXSo1F+@anfIG`Eu7W#a5D0Nr(SAtV2*><MoHMHp#o?Ht|@jv19FU-U2$&'
    'Y3_5y7pRRx`i1&g&=21x|F8EJ_1y+}2#IRNj;52~1JW8;bp6IChAb5v5c<vEO+GSMM3s@&Y~%;l<p0IdBGIv2LV{X)ZQ=0d*51x#'
    '4w|OVvUv($k*%AFYg2@128$21tEGpuPfpu}keSgv-<E6r?{ipe<Q>H!dw6&*S-&;2Xxg97-`@F9T8q(D?{ZTi;a1Z4*<?VUuRfyf'
    '94%YDIBlJnY(Bx9iKTOwp^poBynQDr4pMnd5|4<|ePfizq+?~hlA*LicXknkl}SIUu3ciPUvBnruTG5w(5hETB(<_MxKQ$?-aPoU'
    '*(JCkp8HsaOb)%@c;J1qiFYO2*WJ<xX*a)$o0#N*RF1Vx@PZt4tZ>AKT$g#kzC6sqjqy$b8|y^E3yE=96Q(6Q<*H#34?x3T&RQdn'
    '-!dbSWiFnCsY$<O6r0$0qr@MsGUa*Cj`>>d&B@ap5B197hfmqQR|^lhvMXV0AQ6<lQ4k*!6+L?CQkdjajSkVmcp0;n1Jv}9Pnrux'
    'nr6-^O<PGmD*FUf#jL7>>}%pqOFi;*=snE#amCR_z27xi>bP!nN0v^3kvSnLVj?;`8v(Q;Cq{zZ_fE56mzZfV`UNZ;0F6;jKt=cT'
    'n1>q&!F^sHbc_-ZU=D=QDnE@y<>@Or<fojd$|FSJ;_oHnOMxS{5~A~kz_uuPI66H#Uu?IdoV8Xv>iq)@5Mv-@AFW*{UpFEYYpNPY'
    'ZpIwGW-3B74av1A^T?U%7#O2pp|e3GAiuTU`|Mu#+BFrKOwomeMzJp%=J})Ow1bIAbiN^ul1$%6C_yPO6_jE5=2q{s%NjDH6L{39'
    '|HxF<S-~27>#%KXe<OD0mXmFfAsVc3l4pig1KdGv%FO1I4(1JA5ByLthc2JjVtM)gf1ch>Cbt`y+D>F{wDa4ELx=GscTD5>kdPSA'
    'hC>`*Jm~t2f0bym_qz_d&f4`KNIVNdY11Ru29rM(-GRa+BQ8_-a`c-c_KB2el8LF2xa!MHH5}L1XBKGZMI%}&xopT*{hXdI_Dft%'
    'U)qw*ME$TGD>dfESMtd@wMN8t&W3E3^*#R=*{u(v7odp$FJEX(X&jncPT}B9pdYRCfB)r8WaUU!Iu4{H9kTiX&&v&6!TMO52a-m^'
    'b2*5M$Ybdo`ibZ0c4XtIo?-WlEW(c@%5L+BT_lkd+nORt9jDOck+ya9z&6`Mv`Z5j9FbTCeT?0|fk#UosvBjblY+^Xzg}IQF-UZb'
    'X%^*(M{D8-v~UR3AuUs&S|_pk9>pT*Ht0OoWp#>*%Poio_P*KK`}V$mC`&AG@>o{HgLF_)9O5!hXc1=7FC7g&-;`aX>n{_~6yHNw'
    'cJT<*otyhNuL`M}gcO~DjI})wB+KCa_bzw;w37gtM*lEy-~5s@cx#@{2(IFqK9IFvP1OLUjl#u9W%)7aG178t?cdowPg<$yZVRze'
    '-MQL*(>kjlkFNGRL&t;~@gSY<HGiB)&qv=ZVlpzqoopPd>(`ofTu)z#5I)ljQ!#(`m3_P}8V_2S`|n2#^QGdJPfS*lrXB;Si^svM'
    '>cbO<rkmdB-Pzp#<kvDSeLN5$=j?xWMZ2_29uKyUvS{lD-DJp|DQ?Fk1~u<VGKtvH1g%h%4fPkyyL0m+IOV-63FP=WDWOHP2-6ej'
    '^@rF91dH|on$oW-&st5S^)`fQfddu04>@I-8!U+~UCO5y@}rD=B5L&IK%H&HJgK_3)9T!q-g7fJNn9IUI^gcfh<8SdL(7azbZK)R'
    '3u@k|w$g}KJTg*ExrHb93X=wGA^(84Lo+6az8|{J_NKn2M>452+D_-gy>%K3=qJ(j6@)Kkj?620Ts&G1rGq@W>Lqz$rYtCqT0MCY'
    'c|;|+fho1I|M^wSv7mA<L=mjws}5VsutF<VdnL>^eP{yL^+dKg2{Zv6myXf5gKB`+#vNT4RNT<-s2(N)r<YJ!q-!B`qK+)&g`1dW'
    'D4j9Dq;lDI&@9e2=|uhj)HPl>DX}a{ycu1yh^1>><;aSn{XurY$}v+!*5xpzALk}!23jXWag;a`E}0NXB0kue`0$Qrac8qEVjRwh'
    '?t0eHAxmcjWUyQ;!UiNTF4p|f3T@G8jk)hZL6RkPteD|mYIvF`umWDVFLVep;r4D7&+=b;E3&37$PPu9ARjK&+>A9g-Ezjg$F_cl'
    'T8&E0kf_Qu>0VXDZlwtbc-)K;+f^wgM7p2UQdq=7-p3Lu&^}`^udTNj5C7!I(4*k_A<zdbSN)^z@Jot7(yw8W(k;MyrR7%EZD>HP'
    'QT9?>&xy__0+Ey%36df~V(g!FJmKt7STBZxd{yWUad5FX{?P#9365m^(9{n{)b>tAs!$wITwCV7b6x8j0{;aW^!Ou1QMTMQWUi-|'
    '=$hAge3l%bzmpzPe#7$=FQt%kRlDL`y|T?Yg!8o9SanfiWR^UCaj9JzpU7)AOQo+~2Qns8X<sZ=@Wa!5Cmhgc90{MPHe2#$=PDpt'
    '@m}^Xdi7Iy-`Ax}1<i0E9lU}`Y60%6_;l&gY(76<5$ZYp`vic4Hv&Qa!|&P`b794;dntIrMp+`kTZ%?J1!5qT&*U=%MRZV}*m62h'
    '&iJxnNoH#(BBI1=mNZgwE()q-_}QxNdRTg?{3}2Tox35Ae%1Bs>uJ71S7rdn&gfU8yLF7}Uk@p)t12(qjf5USI8!}0Hk}9ghDQgq'
    '+RN_6==?zeueL>aicGbDQ?`ybFM^rg2(zKr@@p{1=p(3Ar-dSRY}T78&rB#E?h(RBx^89ZSC|LHaUf2#B_hAod4OHx^5M*QJ~Nru'
    'Ptg%zm0!CWrPk&ST`W!JkNZ!gQbhmkEOc1wpN^HTwUph~PfK{cS9r!hHwI<XPo#M0veQ$dpxt9{Zq9XeS`a&36hoe!n93s5Ow{_U'
    '`0Y1R6H^(1Ag(xL8d}-ebUK3-`?RX)Y|ykSIAbcExtN`hC=@15AXHRz5=7fFkQYlw7*5HWlX*fuoz`PN4aT=*&gjhV>J`oK7_mPP'
    'Qv~?PmVQnqVO7e?ZAwcwD8*KOW9~rp(i!?HGpA<xiP}7usk>zlCfFI^+Hd{^c@?*{*ovY}d%QD@LcX2--<cmo&Mz_*&K^Cd_p=_f'
    '2;?z$wle3AQ~6`H>FVrknSXn8Zr-hmT8w4H^Q$(`ua_pKfaj;jGixQuR#W-(6RRfc$4J(P#cGpY#hbMmyD*W@tY-xDnS5qEab9rW'
    'fWHze_o)PJ&g7@2Cq3DwkUA5#)QK@Oj}A1KDL@0q3$tl+UaU&hBAR;KgUNiR07P3$i(38I+*n4FnB3y-R#YB^*SIcg*)&Q}Gct{!'
    'T{2v1STu97gj6d{Pr<M<*3)?<n1>J8MWXn`bULw)<h+DBPhjhYqpL5J#9^CE7&c>6UN?=oM>^Ob?i0M80R)Z<iECAn&H*S6<l@qb'
    'y)PbLLrI#sm{#>SVrGi2{^%h@?UwJUl~+8bqJyDnT3AzO&SzH7!Msa#8ep&%U-^fZpMCAcCtrB>^qKSLE?qh=j+L&ma+~49rmH;R'
    'HqvQmj@R&%n<=O9j3t%J3T1eRq0m;Cn_Kz<Susi{<)gS?>GfFJKer{*{*j~Nk<P^&c1Afa?85C92M5GH;JAQpEZs1~okavk{XKb+'
    'do?DW(X1-wHy%YuT0%n#Ef7UHxPl!g>D;dZA9FQ9XNyU<im>`15|HkHh}ZEYst<kaX<P5@BzRy&h`bnVx>%M6xS!8jjIr?CQs|O!'
    'S)~UKyh`dcJIv*+FgAH0azUKLpZ|qp&ttAFIe^cZyvQt_MkaXJEFk=F!^WOG7%xBboawv3n2LJfR^bEl0Qx}KZr8WElx_5*yBs8R'
    'P<)>JvD_txG%{d3kusL4pj#b=sgXA5h33vvZcA7xf>-srnks`AEgPURP0$Ecv*Q^kFeb2}&gpv(rhC1Di?GG>)kJnztnSCS8d?`j'
    '>+3A5xqI+VV4ZbYm9Y7Dp|7zcI2joC-S1TDJHfjV31I<vcKAYN2%0m6b5ho*pW2Ypni8yqB@MP59Q~EC_#v@}Q`ue{4@z{gY@XDI'
    'T}YSJXhlh@CB+yTQIfYb)TjXB@i8&(73_X{@L@rjEQiHfH`e$%z#;2}xnNL@_<}*NVZq@01<eJ+K!t`=!$}UO{z|M5qYdOmO5?xb'
    'r1<CgU?Y9Np%k6cR|O3lTphSq+Unq&YXf~BWi;c9!AN76yz8!M=F(wUO5F6etj(7i_4Pp(CrGN+x(tM~4O(5AXJbIp)*A8ZC`NG%'
    'ZrbcSu5LeVFV{=2pE&Z&OHbp>b(Y{67~};0b?PoO!fChYo#$5Z@3Pl+9b}o%L!JK@uRNEX<r4Iz!FxJLBGy>2L9vs=jyrbyW!X{S'
    '_zl19yY(zN>q>=Oo?*59cHLWe%5SxoV7+kA0qp!TsJP{oy4zZJveJd5b|+4ZaTTaboCrUj=#+zt+0g$-AGEhJ@SfMgkTFmT%0YF#'
    'gGNiX<}UkmiTVp}eQ~AX{3K{E`4uw7yLUdoz?{8rZ*@PuPH$ce+JSQ#>>KB2r{KktEkHaI**o)O0vC@>&P|jjrssKw5|-emTdg7r'
    '6Zz)Fc?`N;q;<S_tX8Yd*Zqc<Wp_!jkeiwU?3N0Q8({7g$ETo@1m)zNX?PUvxN}q93{@D{Dimg-3RoHHpc8Li5un`;mW$-p3+jH='
    'IaVuFE8e)oQWltPBB65OO1UGNo1LARp03SnEscvZDC9a-KWx_B^&;+u(GFS`lh@YWwwDC}E6a_r2u$a>?bKwZP-~^<7u{wNuLD!a'
    'B2IY;uwxNwsx~FMP%Ol77k$H16e}SEl|-k$n>f#xTb_G9>o+j(TG3q%{Hko#DXV^z(GRcH94|zauS`#uXJ_WMJ?JSWg%YKskfSgI'
    'h&n(EXBr1t(Zj9#iw#Pj7ZxiX2Kh=7;b$j5T6ah^cO+*`*sM41RlK<*!Ud~dt5y%ziX1?tKsmle8VNd|f7AfY-q8fm2#SSg)<AB2'
    '^03IwON?rDPX~`)1%rXu=b@vlm9Bd=i`~c{XP2&fi(nXZEaIDS2$Df&W~SX~oSL~>5VSj5p$UyS>4iQy={e$V&+{a}xw+Z$?4&;O'
    '1tzH2wC-pk0w<C|8O2&!1(5)%Bj!}z7=Y>=P@pQ>URwfIjOG*KSD21)7Q-`VPBR?R%1R5=nPL-GYv5tMZB!&|LYh*B=RoMyYhnsO'
    '_5ap%7rhSEcydxriK*pf{I={>eHY^{8*MZyNWx2;QK&eIQj#(aV3H&LGOkiC=o#dvK}nX;W^v-wazNhl2e$^8srL$v6s*d;z7?nQ'
    'K=yPDqXNqd(PC$yxEv>ONu?vi`bd<#lqgeE=6Eo-!2d8HmzT#AV{%DH)bOva*{OgNx<Wz(okn4%VhfMxO<|`0`TLJH(bA?%Pbiww'
    '8FP9!?)Cm@GakmuS|)#WdOQCvLM<OR>OY>8yHQ04$)KeZO9hPae$(lvD?m33cIRMK1C(tQ0;8lJ>9hj?l1i(HE4wNVn4pUN9wV@J'
    'Z<xDVw$Z4^2x!J*KXCf>A>A)-F*M;Pz#Be>)wg#pA{gw+7y*XqZR=gxA^-_0r>Uy<!-#ctjM)Ajb2a|n0BFYtj0BPsK4R*5P6HW%'
    'qv!w*Lm$>j-7if5q?*4m_DDz9|A!BnOf#ux<%)26pf~`dag9Tl#uxtf{?|_T&0D=Y+i1_4Jjh2VfVYJ|W<yqjS$jp5-TayolKu5w'
    '_vY6A$FkNCQ!&P22Q(9td|k?(>gU)>w*OT%n`?%3Az>r$A@o8w_zu<)z2-stqVGLEl%bIJ=0V3o*0Vbxxb^c}|LflSPWR4lQK-;4'
    'jk^>ar#ogMz7-xToo}x?y_?s1f4r|(=94J0mUN70wSIfqF^>T7v4|vA*EQ7yd9P`j2`+IdJYqrPnjgFmMASwTAZqT2!9Wukg>_e3'
    '&S^ot+D&ZwX4@(4bDsqf6<h$^*Hj0fLcmD>%w>m;kKVhAi4{NJ!PWlLYhuywUfXuMzuAET`<pv>s2VEuZeQ+g-$%t@|N2+v9U;(L'
    'sl1Gl^Wt^GGv+sBtWnVP*kuG}{A=a9+c+OxaC`*Hm`A(!uiof=`Zg_hJ6{4<b+2vpK2>K!dT-uE{NBCSyRqfSq98n=#OGhp4JaSp'
    'RtI^mT<!k;Zo+|Z^V}j}kW(8#ge%8w>aW*Ypoga-$4$IMrH-fg)%)nQxyn?wdj;sZ|Jld1A7Te=hD*WPb1<rWDT3Su!P7a<H)?_L'
    'Qbmah^47gD3>q(h-0~|SMdPMA7o?OZCP)q$a#4(jd`OloCc5Q955~3{7BxMJw(mjKRa$<toxl@k8%HzF(Z!a#3^v2jqI2~BO%AU_'
    'ch{3-hdJ#f&v`Xy)vHd{`3a-%{G2GA;O#25(9+Ci%ZubMaclYcY!<ysV3E7kTBQPycrXthXXgszRd@`8TAK<_RHxxFI1iTJBs@&Q'
    'LnDAMv(<^}1U&c+_%tywv2h@$TDTs9g_2$IGg-IUtb190k%>FoG#{E~hOWA;6!s?_ccm2~HyD=!4AV)zG?+DRvlH24v*UT)pXRQ#'
    '1KZ<P$W2bQyk*_#Hc8f#>1N9n#<fy~S@N{8*KBD*FKEG<jycw5W@hvP1#S%{Of!>fyXDAYRkl33`0yc%y({8B3XgI2_)RMqoqmo#'
    'CLGc%Z9D&@uK=oN0RuuKvR%o>jJy__$3h2bd2b2{zE9IZpqZ<=IT`_avBu*$J(brm>R|7Sh52Q_AqKWEVd9+Q1096A_}z)|7S4yX'
    '^gJL&0%@JIs0;$e8E!ZaHt3ZEZaBxt7wERCwiok2BpcV=n3ECPvKJ7WfE7BSS2(TH3GSKr01AL}0$v+aDRcxq$*rfzLFr_R@`tQA'
    'D=RK#+SSg$zRAYXNrnNzS@Q4{QQI*FegX!bAol4Ob{kLiD0=%1n)d9I9E}!pIyErV%yeGmX7!mZoZRJh!=BV8JtLPGI@98=%i+vt'
    'O$X6F%ypC*Fsbtbk6ayRM2xirq^YSSM|lNIeW)EY+sT9zjbQ*6?ioywpII9-hdszKxYfDx__Xcpoju50FYtgPYM9S{2s<avOspE5'
    'kJk*&r#I+hBZz-&1ZnmGH|y(}97UJt0$JzDae-p3tb1~2Os0{gD6PpEN`;DieomiHI>#grQUWC{uG3dozp(_1W?Qz}mk9iI02Sy8'
    'S#x!>1#mg2S9Nc<-2GYgt6tD)1|cP|Dz?13i}G+j-fg+MOiky;ryiB=^?b~!KX~#S8y_E6?SlFadXX1356fjxhq0XZ8=$TMa19M('
    '!$QndfaJ<ycPFQ+`ErsMcWRuxxTXsi`yZ`Gn)H~}g#*e~;FJx+^*Tsx8&_&uE$@w2Bel()o2*WI@K~;|c-o`V;_|ggsjG2xCaNN!'
    '*xHf;+mM`2<!GEqry4`G$vJ!UWiU@b)u-dE!#6&q@)xy}jl^1VYthE*!J8sCGAD!+Hy>tjrnxQ8?Ih0*Q3Zu3DFhicZWgai5KkA$'
    'a>}myp^pn<u+pXhnTTepAinsL4Qe&yHZdb`;m_onZo{i*g#FSn#Frddv+;3OsX)12a>1r5k~Zn!=9nWWSD3*O1#RAI>0^p0xUK9W'
    '!okCqh4FmVTg(9Qy-BZ}A=aqQrL9r08lM`eaZ;xjKwUmW^9c>AxkQacD=n{Z8AJcf(BhRyN26mybU<xSYa?2745&P~8<AY#XJhZg'
    'p1y7cx2cN9re`PJITxm3+sDV+gja>dPZ?t4)ft+kG^1GpbImloY=QM2dr6bseo0fFUt&A>stNOcTz@Afe@2;Qa)M7Ecz&zEhKY&t'
    '#9Vx~%XzN2GcyvO6sC|*G?a-~<~%QLHh2)Fd0d!kgod+Jh%kvHbfxYtH&cb&1R5Ec$<?(?A%`;CHXz5R3=>n3zt0TMxUIHdse8x3'
    ')a@Ju;n8OOk1zDNcur)l(dSIYo=?XpGApi3NCr*N)#RsWU5J`wmku?$>{ke3u&>%FiA$QF=!p3L)85-Kw{aYcqJL#%#Rg!4AU;We'
    '6v!vrimh`b+eeh+mr%UP0$7k6f&h#UQ8dLW*`a+EOF5Qf$);n;Rw{~R=O}d)TXv)y`@O2<{Sw#xs1l&M`3bi_W@cx07a(OPx#!jO'
    'IkAY{osXWLp6;HWo^JVj)5SQK@}cH5SKN*+<!mOBqqRw1FHxXHKur?{fOh+6d)eHIs%Gj)Gk8BSc<R016IUcu8B<6fYCZ$hv?)f~'
    'h2+_$6-kNDHrY%h3TS?P8YbEm8F3uctA;BUtE;V6Lw+!9N@7C%OW%8$Lmq{K9svocfJdPiM3OvY$c<Bv2+H^fZ!>lPqz$iEUHt)?'
    '4m0w|cvr)4<P2;|ns^PgX$L$S)tk{xc2qZ6?B?rtzQCh~ACSJN%x4eTLvB<LIqKo+o7jUI3S;phd&rOKAumz&hB&?{I7nMJB7T#c'
    'GFVF-vQ>73tSK-r_$uSirFEV}0zrNWMgwV+_y7D!JRgsBg|w%d;W`Aza?7N|i>s5`)T;xy(f9T|eAA|30sKq&PrX&AC!Fq@sJA*8'
    'f3n+lt6tr!3a`nBqD&q0DRFYuuSXuRq6aLYEBalrfsGgy#D*)Hu3OW=ya*1mb?8TY(V0KgTb=(Gv(ZCS@CM($NNo~qUH$UN8IU6l'
    'm!GGgez3I~o`t=*+T!Cce1!jouihGba8bnDF7SzFLcfP{!UKf#XnD6moNO-e$1zPiy-?e?zWnna2d~~4{^}DE@2!G%Wp?4<T{N-T'
    '>I>KD?cKcFaqad$`0em@gdKxLo9#kD1pXl)cbj(0bWn|u;|VrE?ycJ$U|?tjydx@-8}8l5rrpK0JHxBjMI0n%0P&j!QbgBvHh@|{'
    'aQEALb@5DV!|Gyi`;)<^SN{A*3@rAutMK>w6+9S+og`k`nL;r~+tevgd_bD{Fg$~Ssv9+04gg3*zwlsDthH{@4v0s9mH89yy1QO+'
    'I|mRhfes&^(dioF6@!joMAqFKgHP@VV;+)%r#7kp(?C)@;Z~h~*ChuXLM7)ty)pRRYZ%!?l_#Xrr&n*$d6*FZSF#*~VeP?yfOBLm'
    'ZXy=Z8?0FcG1lw!tGzx#XY-fgwJ!&^cL#622LMo%l@HG2;qZgqo#6+!fX?WA`Q~{%X}*TX!FL|K{<#VaI6QxKxN{YUh~WU={=Mlt'
    'J|6J^Be9_gprxr=%k9E15XE?51AbMUt}9NvoeKO;rBVx)4~YUCT9GWJ%ioPo`wf!<8y>G^s8J*CLevXSE;9s>B%!qeb%HHyas%9*'
    'fVB&c4R4L+TUQlTXU(<iADS}20l+IRV>|AwPkG%bAmRie{_WetYj^2LABc-13j1iPXoM&<Da6QG819}oLokj)gNyEI^Ilh>VXr~A'
    'jN$=iJ93E8Q;vta*LG*AB{k`TU*5n|VUq@l_^$jOc!J;;!}l*e*u6sDZRQdYFyLA76t;p>(dWtR&o79$dI@j33*zf*7ZcxnJ>^p3'
    'xlRoaT*b3}WEEWzM{J+pO$1kxD%X_dP{g8y?J=p4zAQjeE9)DRUR_}Dc@jM-<&gyJU~uyi22dPaxk$c3)MEsj*oTN_u(cSLQ0nJ#'
    'pQAZ>M)ToJw<qG{N96P7y#K4W3SWW5daH?Xk|C>WWI<bx^Zv$fu;Blq2EF<o?d5cZ94sA_>K&uGqW=q<qn*h3_DZ@&32QWAr?Tp|'
    'm&qDG@q2H>ZR`bN*2iI%kO-BUz0Ju0E^}$)C$$Y@>3MEs>miXBTK$8I=LTQE|8{82o&UGt2bXZQ0c}q9R+StYeDU7!U7)ecvm#IF'
    '*z$M`KSMufuvmymWRfDA6gdvddVcucU1mkI0!9X(nl<={%3-)7)XYHD4AmXHat#6c=+^MPbK?G;bN4^nAs@dx0RV@;_?TPIAYh1d'
    'Y#|b|`+vME5T18woP(R^hd0j+ZvI@29U6P^9&nbsyqso5mLVpPvj8*vn-4U+A5Nz?pf1ZN=6SFm(Lw^0GmtsQ9TF*o9MsaM#4~Ou'
    'Sm>YnO=2H7P%0M1%fvoH-3B*$Pq##`W$p6>?EM0JCAmQww_h?hO4<Ewlz?x(h)$Zq5#7~Rr>AyDf=($y8VWJLcz_Kj$en2S3TTc<'
    'Fj5nK@YYq-Tu@ltym|lAi#jy$9Wl7`8hT!i(@&^-15o(PCnloXslxZwUa#GqotoO%*hqow?DZ?|WV2Omwbnd0Rc)<Lp)y&U%Dwc%'
    '7oRMk72{t3Iplf*m4jl$YYLTJdQ$(gZ46MGGL(>mdDU&W9TXLAXO28E@K|yVVE5XU79e<%Jf7wRsC%8wcF(O%(z(o>SlR5fy46-2'
    'zO_Bl0VloYr2IJt`@ITU(>l20?YMQf({VfP77)!Q`RI0_++?fc;X&30s1K7>Xss*XC;;o2y`_p4C-iJ2lo>0=R@_2Ctce6?#n<Pq'
    'jzQ7c5h(il+%*c<dF3mS1<oc4nc<!D)&zs5=!jJqS@Z<bylo&gE}Sk0X3puXkQ0+~fdl+BXr-gi8HT2ve-3_tfQO~Z2W+r5e%R`t'
    'gmw>2IfhPZE!43~BR6ka17x%D;TM-_vq991nn%vI5wwy5Rb2cRb|CbpiT`dU1#Fgx--CK7)A#O@HZOeyB?BB4%KM>Fc=XAm#l^-('
    'sW^Rje<&nQFe_es#u&9R@lPwmiDRqy5y8-RUqP+${$1FqQ225=6Y{!*X7z@9;XWqF+_QKMSI{`|6o$8qzQT6vPrg$vawKM3gnE*S'
    ';{G464)483zK^g0gl*&HPsH%{|1-R@<0nb}h76tTYKs^#-7>3vdxoC#8G0Du_itYvympBOByr2moPJb#eIMoiA8x~l_2y;=U22Cr'
    'fADXri2Ju+q0F!E{vJ_=^{<@gSmSv0L2j7`w=c6}E8y#f*|AT)_6_Fne4>k(8sW-GdYBJQK7W+~39SMTjlulBMPkTmX^KG~s*~u-'
    'iGGvHf{o4yfkCM4fUL5}26-wJP!j8&+o*NjUWne=2YMd#r2BVo!z^67|0&S)r*|H_atn2|H*U}^Vp+;myD-w!{2@Aeq1XxJc<)x%'
    'IQ@hq0ZMRx|L!?-O2@VG{$;e13_c<Tg?cKMx<tm4Uwo-ql5D%ud6*8_ctPqVT6S*1F7zU(2};-9J@+k}zqX6O!p0SKQ`y(ek3k}R'
    'K>fY`wx2xy8+O4=hP=LEJ9zU0(zJ=YnEFl#Prd+FlRS=lJ~(%0_|bV91bMs56~{{w@5lfNAV0&|Qg@>`lFTi1ItSo5*6`rcCsAgg'
    'h^!BEYCV>tJ%JZ#K}n4|B8Xg(hSR<FZ}t<|`mIX`_Ij%m$HdZJIWy-SD(C0Ci3yphcuasHUf~m-nM9%2T3KnhalQzMhX+Xy6UNDW'
    '!{Z`W;X%<uv_<)fr5ia6vDIjtY+-25U?eZMTaEV;TQcCwBB*iA6?j1oTu#-EPc1!mX#UhA%Tp`KD!QMadgL*R*!>vnSmx-I`w%}j'
    'di*%gk1O;TJM~BmpI+*>@OgWwilJ=G{xMfxBmlkEvDSv$dD21Odjp*Rbn4W`sZ-q;LPWtTQr&jL>&2(w<-}A%#s7Gs)oQp-Q%AKB'
    'cte03_W2US;*lp$9)0fF#qts$YRjtulpCu6F=^rOz^5%6oDm_3i)|JcTg$5wqMN-=3tpUX9X>bY6ix7_Ch#1v>(bi_=qdJj3P#}M'
    'E9ls-*m?;X`SFi`9JazkIr5={??-zvxx;I0icF!mijB0|d<kIb)FY_F5$ZvWlYd+CuS01W8Ms+pauuB@Fu6Uk3tXslOh7CZ+1?JB'
    'lR!zq@*#s7Ok>i5eUz2o7=ko%<5`bP@`whnR$btj*IVn|(2$&7U`Q?sucR7-HK<L0Ouh*n^ent5h%$oG&sm1{3s;99yoH?W-_PMQ'
    'G$GBR;|3S9{+e?{CD5iD8c8cK5IM4E@Oqgw4Emtv=Hq*moafrb;RTGnf=Uq|Lq*M!)7yKNf`?!R@Ssc7JD!WP0^7Th1F&a6jma89'
    '%a{o|kc)!06|zr`!a8ncD;=ljjz;|9o>+y=?&u}qL){tyG?!3d(}4{WP+%!^+`R!ePn%5gh^-5<$-&My04mWz(jxh2K)Ik^ySsAp'
    'BG0(!aOKvQI?gZh|78M>nH#0X(A+KSTdSoNdJL0$(r0M$dXZ>ZmFZmBb*ihFiOr2-anUv{L>LJ0077!TRT_UzdQs)@hMj>2elPK0'
    'nGR`R^~HJKKPj6}#JUbcL&h@#CzB1rg9bGMB$JhSYBSl64U#OPV6x4Xzx#Ob)+NB+c;bn|PzNwdKxH#Qpt2bW6q+LCj{s2eiv~(Y'
    'a2i~=D6$#Lkct)q{4BX)xA(B19`3L7LDDg-Ay6gO6dHrb<L?s8EY2ZY_I-e$#Qvu7xoWS4^vHyj4pCNG;tGxA@<))k(&kL&(ugOX'
    'I&JTcUR-FR(90{ALPw&S(C>L=^(a54URTfenIDsqfu@YW3UfOtfgx7uJzCBHF?>oJTw>G$j<DHk)f#S>##XZhk1N>=a3=cOpkxBJ'
    '95tmKeiyR61s^5mf$WI0SnHfo&zOeM>)KL8&7p#>6H-|swId0SIwUoYr2SK9>sZtWb`Jm*h7`smBBgF)Ar<wUaYzj6LmG*j@@O3Q'
    'LtLH)uzLe^mSpIh6Pg-+x;yv~R;7Q)Nyi%z;9K~V$Ue?bGB5UV`7sw*iP2m-$6Bid{lS|*$D@44FB-_+xdWJGP!(cf;eK-4-;L6o'
    'L?29sp|7=UX(&Ms&I!|rMLhvsYA?-APla6+Ps>ezh1;-Yz2ie0Som(I(=r!+J|({INmoMsZEvy4#~MAa>NG&bS1e%EYJZ8q_CPqO'
    '5;$A3)<Q@TVr>L=(Wl)7Unf#y4!?H0=7*rB6s)JzCZYtSVfYB-i)xca#%fhEIn?&h0Uu&`(cD3Pvfe{M<C7YwRqq=x9w<XgmzRRw'
    'p|tH_s^%+SiqQi_wF&#elNlJX8f;@TFkIdNDv2+jq$rb5fhBF0iBwPIN$mAkq@8~+J!Sthv&kry{uS)+qL?RA5q}81*HzS)5O)og'
    'P$OG)aWnhi%E$Nrv`gh^C~w~;o~r#w<RP!&GeZ0|f~7wE1hLMRRVu7{l$xx1?Ap6>tCZ63P2DVq{ytfnE>LnKriZxFsU{{j@DnYQ'
    'qo&GS9;ciKN#UMp1Ke&cA^afSsFsxJd#cy**5iq!Agf}xyksU>aN1rEQ=_ORIDQV=T`KW~*?)4HeW$Z|_WQ75qaQS?vxnOquK~X|'
    '&!UQb7Rm7}Yl~+W-FA<h>ds2F?d-Fy)BNHow@N<}(Du|yLS^h^s5k`|AX}S%0c~RHKP?@e{L%7Ms^@llaU4=YJocD|I^}|DvKe1*'
    'HG8Y&dHn2~jb22vkxuzVMG}c+6~;mj7x%|6dcD>7sYhVe6Kwwrg2YB^m_6TsjL=bsfd-b%d?|d&<>QutW3$y#dU-CQFKtj3!>c>P'
    'd%L<HYhV}=)-t7)%VqA&e$CKq>*<y|yr|heb*eT2GY(VOtex%D&H}n{o;-yySv3)amo3q!9+{8@0JP+|nedBA=%kG>7Ip51TG54T'
    '>ipr)e-yC^*+0iyCR2B^wMH2ST5Aijudlu)VzV(BF(;OoKuai<N=Tz&jG9SI#MoLKQxQL84o-~l;g+|y=aeZ?Clu+H=lSarCc9oP'
    'Z#l>vmXidKTbrdc?nye2nN3re4KyyVJlO}P((IMf<}zM6L9s#1p!#?+H75I~Jgnjbz3|frZLc9EoOCJe$xlK~^iD;5ZwpPy3Zezy'
    '#LPJuEo1!3(=F&R4pp`jl=Bf0*-ep3M3J@F9B+l7pEFXvE1;HCcgx9cuWTZ44$-s9L3P`@1Ja|ggEq$qhc~Ds`DtCeo}bqRYfl8y'
    'h03Ef3asQ!WVTb3ot(~9%4J_+TfpwTUh1U;4<65Rf1<LwdOg1CoQUdxzTicM*FO^swJyGG1UJWaBKnmF4BYUkM<~U*OxYql3}?eR'
    '7}ap$S&mhR2A$I(2=G?bp>BF9NrZ_lT&Yl}T!zM27A2q#b|qSCP|0ne!B!ROQlTYpSr=-8rargLO{=oH6mglJF57h*8VrT00NH(S'
    '3knA)>v{M~gq4haZwv1p>0^KxTmRwzVt}dbm`{1wtwD9%>9#yz(a4-Ku(^%Uo5;3jQ5}2%9K96nQ)u}>U;g0&=Crftl;!|~?`xEt'
    'JxhU-a9;drScuaB2*$j}vm5;FPY0|!oQYXvavYUgAyL6;9R;#^A&gKG?eqfiL*ez|Eg^EX)d1!K-?W`UYj$iF#U<ebiwRY`crIL1'
    'oB(EvV4%}uTCp))L|$z>woK#3*;_87=L=_N21NeEKcEVbB#n*vLca@eY1{$hF5{cW9wQXt&j@_UwNZ~BpaM~oS;t#klIK6$>dA8('
    '5O3lzt7C%Lfn2My-C#BXpWa(*V|oDrBZDs;2v;6m?b=0EO+q&Yrb=i2uOI&M*FJYa^$`gTG=ssXR}5DY892*#Zt;CdLZoZ+BS}`E'
    'Od(bmq>d=Z9ndndL^3cT+dlub7oMN>)t~_`7~9LIW#vgMPa#t2mqe9+g$t#%&<i^X+sYqek>oHFI=$P5<xE6O;zWn1^bs@~#)z|O'
    '5a2z~JQ329olW7aI9}6+5>cRJ-ytocWmx=7Vg$boVMK{x)f7lH?DScfKJik}$%hAGP-5&Myol)T+@kA>^-a*p$O*-2Jf>91F-nT|'
    'nK4uEASiQE<B`57@!)}V@H5UY@>+^qR!(!42>9E<+zmi*`T`od21w_1nsWW5GVd9_>_neYdfgUw6;w|GT#O)@C@XTBBZ%PHBB(ip'
    '52sandWX~|>Ce3<S?Y2|DjQX0$}UYwJ}@+`atZ&*9LYYhPgo{{zhoPGBwF&_ip;sjKKH06J(%pQuY}EopU}5i3M`BX!3Z~;*#eVm'
    '7`UMCQ}juWKY^LVWqsH^z;rqt5b<Ku?S+zC$yMbg^s*{@b6O|2JQ-M9@z5NQ2#`rw#f_jF8M@F{p`f8rT}kf8-Rwhy=FJA|EJiBH'
    '*izpYxO34u=|bPs7iZ&rC6FVeaUwyTPD~(yD2goelJJKuvt?s!;vP)GBD?5x)y|2E%j9nX(jSEz$#1vD;(m`knccSkpf-OYcyS*%'
    'CT!!Dks$>6r5xC7S`ICZwaLwhOD%b|B<3U9Tt+8}K!T!B=h7CzO*5V+D3#r&<UsO^WK8^p9_IXd(B;IbM}91&;&McNS)#|Qayi(}'
    'w!cF+`&;0LSwhhE_>htqP?C0<UT-slAtm9<*r1Ylg!I2Xi;D6<KFpANc=0bfjwBh~gp58S4(2k2ddZ#RcNkzu9L(l(+5C)rMbS;f'
    '!CJ-5yLI`lvI1}F`T9(~!mR3Xu_cVyk-`riIVWUH5$;yTA`_InOc)UygdY)-4N@45K^Orb*#)lIn-x0N3CA)qvQjcIDW~05y{RZq'
    '0=O;)n=)a*YYFs1g{l!*F5(9n*$P5AA|Q@JBm9`o6|2>}H44tMVE2@lz}WFRIMkd8!D<Fj>tjv$U)sipJO`1Z&lFdZAy?tx1Vxv`'
    'HyB}3WP+H;P!KxqS88BeK5%-rY*0(G5j`f3m8S<5o?9Te5qL2JZ3v1+M#VVXhERd!bV&;JBGNLHqyhFUn}`52y$(<XZVYAx=L%1i'
    'iU}shU}O@37z<DJLAU6-^%)c3gV|DkdfJs_=0{BlSKed9eufh09Zf*t7JTHWS%?lf6GcS%(9{%zGoJTnTtY%in0qoZ2vtk960Cb+'
    'lv~Y;t<W0vhpLGcW0mR!B`afYivVp>79FC^$h;RKlgidRnE1jcV1J#mE#zTa47OJ=30EVHsUEm05F9d4RMeX8T#$|VP;`436dmxW'
    '$t9Ps7mJKMb!%)(bwJU;<yZnMTo-P5#v<pyjr1L}rN9?GVggKm(NyUd;7E{E!rgQ$p!bfQLt~Xu_@pt56m&LNo0HwPQzfjW($i{9'
    'rn<cr>^8TA8G8xlvshqA__M;AwazktxXN63N!CE>C^nBqce~njekL!gnIkA^E|FSyou;RHvzo>{RJBrI*^J`SKK*IO+O1Gcn{CPf'
    'i6d9B)tHoD(HJ)uSTPKU3LV8w_~P$TuIx4SOi*g75DOo{a}HK3wSt?8LWg25ES_bQDy7xY6r6TD<X9kKtxHplF-m)?#t)rhREmNg'
    'y7E=<7ha|~lgsCs%DiUydnI4UrAu<fbXx1}-Zx=PK{i5hcNrvZG>Xh->ZN*hpM2e)m+YQ|D0|#D<!D7C7}PYm2L=6|hy?=!>wYaV'
    'rSQ)@SA4&9YcyZb-7#~`2T<#CIDZtmXw>>EtJUwJft!(mQkj??P;0y6Qk3opKIPPBq_(^#Gbvf3nQ7agq+YAls5qTb3Y{M+Txd{;'
    '824z_>DRm#D(F!(sx<qDqtQ{!G8+ZSbPy8K%Es%hYDnQR`|V(!o_==>V^J)ikOgT`4FTp)d)IZ>CKWlFpyw4eQVBY(9R>DJ`@oay'
    'o0D>fH!Fy8CM#}l!*!bx8u`9?p}lZB7$$EydcATmyU7ufKCEL?0AA#AZsh2*YV@RGHymI1*)&wFI~Jb{t;mDLic_q*<9I}vwgQ?&'
    'Ni7ls7IR;uV(y0_ZqGIxQ0%I!UZds@Q3+{QvoQUM+5{SL&4o<dI70J?*iD9l4$n~PIBuD@s{vjw4=m&^G|;B?kv511*<@0*DdIAQ'
    ')(smCQ__tQYO1bOt@jdtvNZ2Hd2QCb4qJt01s698K^c=m<p+woDg2#?kBx#Ju-chg!XfWtE5J!~amptkGE^#RGV<nR>^*4J&UYc7'
    'zYF>N|MQT~;UKMqM4P^l4pjorQXw-vW7|ILsLSS-PQ_R*6?5)%dM?~-aOZ4S*ya=%s_V>ju~6UUq$zfOl>J3-&gBdBQc*{51`RE5'
    'L~jOdwNNj97rptr=*{0nZ~i|ydh@7^xowV+EKhmdjt=E4&s#P{79BP5DmI#z=wiBf5vCiSj7ZM&bXVK)o%5Mr;*D(zh$Nf}2qB|@'
    'j7z}qQMd5Wbb=8=xcLYl%0Sp=rxFO;yxQ7$-dS-uXfwOU;j_r#X!POIV!s13-gP;Gff=GD+@;Z1HoC8DpfAGQaU&G=A|fTw*P$sG'
    'H4p#5<fJ%p<OfHOyeOW0?!>c4PRxqK$6h@A!$t9fql-tMICex#PGSuQGdl-TFzO)O*?G=%hi*<y3@Iq%mqes(L{(7EK1WX05ghz5'
    'NH28VdcQ#z?z(osBY3N$fb&KEK-{-OEd1u7S>XLhlk_OQK6hCR?(Gb2pBrA=jffYg>H+I+Y}(a^*S;Ly{za0al>GMYn7WOAbuCc!'
    'S9g-)!8<>PzhmlkB|!wBef=D!eSH61Qry3Hb$IidO4>W7A-<btw}W>I?wn6z!ph;hzaLYZuki;4@Uv_8Z@)5lbr%Dw;qCehH^w2r'
    'tGl84gWtUdxO?@BG4-nbz)VqyzB}VPTXm2bn6>Wz;qD$)ykI}~_83vS-)ID;<-$Eo&pEc%hSyyUboBbg;ro}86vgP;m*Z<!8hHOZ'
    'h?2n<6rXG7su;YoGroZyN<0oTYQb=Q=fUfrj|yoRjBYeyX{s1gyxvDHPI=@KUY<J4H-Usv!ZnxXINvF8$WtM{>FO27F<9WVx#2PU'
    '!M(#RQfO6-yUID*Wz)gX-lN;)kk7$(G2*stDmvKqm<BmSbi~-vbyqbS4iP@O#Z9|CyteNM4%{u9+f>mD#46@U7}J^z(jA6w1H=e4'
    'TzB0D#j1sNF-C#JBEAl{8Vr35?FZr$a2Pd;dzzFN#FG?K0se68Son(}Uq=Lglh;IKB<NW&`mU=P>n#w&OJ~O=`Nkp<cP+kfeE#s$'
    'M?iwJ6by#^qN77wEx=b9E#XE-{<6NvV?_AqD-2Tou_Ba#Tn*_FQOPc{;m~aoT{^xEDNCFm05@Oq&N|YHyti(N^pv0N!VF19jYw}9'
    'GcXzH9FLgu?^D~+o+58F8VZnDYv>Y%FOH%v$+<0nPJRf~w<?~5=>;%b>#YtRv_e%sYL0B{8Rw_{=GW)m>uLfx0ONvn?w)q>fHEmC'
    'Orr{jvhJ+GoQYAI0%q4pVMxkjZjahrbxvb>T8p&6sJkSFpX@rDUGbFXuC!7<-M6EMeHhpd`AR0mao3}&N$iF*mnguK-1-3=JoMgi'
    'b&wI!lPEZVJs)$M4o+bkZ%%dy-e+4$(QF+MPhn`x_j=d^M(2svY^V{ag!}<0V*wu#EL`{0nvU<&6i>UIb*BlSIZZ*W!1vu%3vB36'
    'R4~pHOaahWq(+qV;fArN#1Xu|*J>ge^jB87*XPy{1r3S$4F}+dEtuD^2EQk&k*1sIBn@?V{t2mK#qD*?nGfn+yc()NZ~`N{iWOMa'
    'fM0JN_Ykd(29oJWT?+#O&=`(3#Xq-z1t&3|MlfUmvL#bo5K<UA#tP2~%?I(|WBsaQ&&YZUmP)5fO=G5wI-1qt)uy7<ic{I7rD1D!'
    'T_4s!q^AAg6v(&HZ&p{CdgWZ>)@ntg#*8naF!3aaU>_4^3B-iL0)e2&(IKLT;dEP6VZld{rp{w#L+FM8pitwHs%T0qwm@3(vWQeV'
    'p}+M5em``**};SMO%rB=W~-Rqb?-%glv%0fL&PhDslpnw;_v|oZhhL`U;cney(JcpyJx&=i_jRU%Q~t8287Z=5IL6TGH!WXRm>pS'
    'C2j~3r%PMq?uMMoZV$GWDe-)(eE^tlvj)u0!Avo9&vpaV5?UWkCP`RK%^t7<Q&Tp^;<IGn7`(KbE{OMy7RvaJ>%yy#G;dSf=(&D%'
    '^#Db`(n?FM<w+7?R6NmfUiKP<3ha`Dvgr|%3aPqH;(ponLm6$tyM6JG@1vU1*i3Sm7AZD}<Z+Hrd~A3inKWmv0=5**AGf88wH2UY'
    'GHI`ZY)h$G!EE$_SwSI%lY;dn+E@L_$1OtF-Xl<?83T@!*c|+CeUoF>`I7M{^9hZ#(6+&t#(Jl<4ocW*jAGMgXXTX7#@9X7+p{2<'
    'k7EB)>ZC-pSc}AdL|O)4xgb{BG;|B&+!5Y#Ce-L@y#M*{DTT?WzsLArukDE8f4TnPGKIi50>c01%i#yF$+(pQ^8vx8``S4%gMmpi'
    '1$^>9W6;_g=P)82#`gW$HS_BMasQ8Z2d`d-eb%|bYp=kb_ukd}pWhn1eS;!1k?ld;|7_>MuYSStaqkY_e?>J6DAa9JIDo4=7*hAa'
    '#fuLv+@=@r-hoXq;eK%W^6=eD_dmN%VWBZugbKU4Ct)*a0t3+DC3B7uh@nb9xeOhL+C#8-lw$bB6#($T6|`qCpjUPdXms77c%kp&'
    '^)uM&-@z9<H;CE?*UzK%09&R$WP*#qM_-wJTsbcWZ+;0V;~&uQ&iTQuJJR&RK<&bW;k+qcF?{bTu>}M6TYvIn0GmAr$255JHEfxJ'
    'LsKXlo=Ln@_wRQHAKlWU<;cUZ^ZwNxinX=-@!;Y)o&=5oHhlkQMwc{{iyZV-(bD~U7ZGr_8DRL_4=(MC2gy7;L{L|DhW9?!hzDx2'
    '3_=9=?e`5hn9jxUSC_Fvj-&*{iByAe@yQSbi$frZA<=&HpNS%G{31l>VcbC-TvtKdArYx|380Vf$-s4lt>1h+ymx2##*Oea@k~NN'
    '#p9vc;N!danO6>s9+8K1^Xg~#;=%hnW4bfnL*-xHMilVChwttH{m^Q%%~}f1eXO5L!wa{9>ju$q|Lz^)H|Lq+F5JNv4_>)#;1@m&'
    'uiqW+T0_6_)(C9+4bsqQe1uD5ZXys#{aydhI4+Ea{>~kRR---a=Y!v>;7!+d0b_uJ6jlB37PJR6t4wgXuH~XMJEv&@))@h&u>yIG'
    '3~pahecgLVPDMCY?2h2Ra&hqMYl927;9p{pm%kkR?9zjuox|que`@m6!6#QRDCk$0gV>c^RmFxkTNr+JDP<3HaQ?iUJB-|d(MNCo'
    '9C(1F$Ol(<VT6N^d;#&VZymr`E)RZog&4-Gw+6RAk#Tqi?@)aBn{TPYjBjf6)m^gesb#{MkQjztD0hy-)twu>eRc5RSG0&P+`E4-'
    'AU>d#q!_#f{|sNd0O}QLSjd!LyP$a{OxhJ>ufM-U)?6gqKiq~_ib@7|FQU;Iq+^IV-W4kT=dO^kDsNtV@XD7OJT{CX<iGp{Pyvmf'
    'k_zmP-$9@EJ_ep?%gy1P^GdMXzfEb`?tk^_gAaf{zr;0wA<1#(qm~w#T!}dV3uY+Hw(n4W7)_B;bB<Ie%yzDrQ^)i$yz@Q^2>fhV'
    'Xs?)nT)zTbR181A3gr#O0kjC33t;p+|Bfg{%<Iq6TuXp_`qhJXcOSfSUa<gQw4wX~>cZG;A;AspU%$%l?_egW!6jgK*I7V}5$gL@'
    '(fkaZ<Wgx`djjWJ`ruQaX89`I6I9eX+TtMCC;c+<gk?uwTm@y5)k0yE@_~+w7A~LAqIdX(r;a`+o<DZ@heuAZT`x2!?a&!W(1B69'
    '$rMBSHXW@=8+c?^8Ow*tHik<avB|LEY>q_4^YD>w;>#4R0$&6Mxfj;`HajlejkOzn{ZE*A0N;n&wb2(jJa!UQb4%|Q)hnmtIg=Pz'
    '4oBH)cw~a~VMb%*=Dxbp{-ZV)Lq*7e)GDL0vr6M^$64t(?bTzl-1F*%$e;;hI*_F`P#wE?-tAO5HAMQ+P-#08111qdPX@C!8QFt;'
    'Oiw*xe$hQVfvd^<vhFqEQ#$a{IRh^X_Di77HoVQ)Z&kREKnpxMhzR(mC_?9`v&;HHLE3zdy9j_H_1J}~Xwq=yI8L@ScI}cTf<gxB'
    'r=SY&>YWZQG#PxI46xjoonBxZ)fk?)fukt$Gp@Hfx)329PbvQT;pI2P59l2S39(Zue1kbPI@sr|W+G=bof<K(nKARqBZ<U*2z8;k'
    '@GJcgV|T+cSZ|$1>s+VRUs?5!5d@mV^!%U^%Hd-&zX66rFoAT1({495*}TwG)>?mpM+=}p7U$8YE0|~u?MRdnQZs9D5;HTt&|R?3'
    'Nc1>Q>H&G`^ecR}K*IxuV4YQ<(O851jB(mP`L&E3p?zq7y~`u7dG)%B7uXH!iUG<dTaPidvxCIiswMGs0ss&z&bpf<Ly_D3X=~GT'
    'f+719hz=L6#3_Znc6hKDEkJgRrsJ;gdR@`lXoi3_VS<&YhJY?8q5<@f6e|E5nX23_Lsi8=qv4I+wdkG1NB|^jI#D_=KJ(m(lj88R'
    'i!Xw7{+Aby{z!@F@srIlV}6J>?HBNBKS-q}AD@jm3{wN+NI`5R)K|a!OjIdyK61%Gi)W2JBdF4b3`&Zt!x~zIR-u}<PsS)O1)n5`'
    'iEY77^r`Oju&5=dGoi>&3@n{W%On<LyiKJz3y^FhIuD+@Os2%Sdd>uMC5=`Hqen^EiDj%$eRzdu344z)`wtmm_S=pyr$#81({AM9'
    'k3RC)d)&Ey$hdRgcHH@tP)-$%;IYi!gUtU!2ATi1gDj*dEd!o|l4R>jN~WU_I*71NJoX-U;U6;Y!nYmww4Pj7vL~G9iVM6Q1Ih_~'
    '5@8-d>^=JFf5_;k_doj4yI6nkM1f_bSB4R%>~J7X*?zXc)`raOnT=vdvBOqKv4}K<ZMj?E&@R#2tgwW&y<dFqmh2es7SpXI`z_sC'
    '$TwB{@!D=JA(vI@_6z%xrmd{WDC?+lf(Y@dS~>^3eNliDJ>glf?Y|Ppl4iwR#8a>q2E*jYG8+u;N$kmpyx4ZS6l{iL4VgQiej7te'
    'e;@DGT80Z4;PdG3qDHA^)r7^*4)-?zvEIiluS{(F0FI){jRtPNYIhFxnWx>JI9hWZ(|b3peJQ1??ryO6Q3^D3I{SxzU(y*tdl*=}'
    '(Z;z<ja04t+j!;@4wtaEfo<~Pv)EM-*D_WjtpN{)#7Qm!%**#dV~;Zv20J(7ejsW+BtWgv@T_l24gA|dM1GPF0}|$R7zGmsUT=FZ'
    'zwCS)n8^RotBEPtc7X6T{1EpKCZ%5*1ts}6jezjsH={Y!f04L(3$-YB57zpyBpR+z1*_U?e4k&Mi&pcx4Tl_RehmMYGILBG^)qhO'
    '*lQtF<V82CTHS5*BHs6?CkNImZnDr-MLQNmimAYoS7roeNLF}S_Iq$@HD=nl5yeUBrXqKWV{x5RB7wGp+6ZMaBh7s{4Y^^wATeV3'
    '^qLN&wl-5oPZ256LbMbyKN0%OH&jM&_bodnPEJ;F=uwN;Z={V>TkTD=)hFTk8#Yyg8Emwin%Ue_^4&Lut^umG1s=W_Z}8XNBvMK~'
    'NAV{Nf0CAZAzewL7I#2#n({q_`Bpo7)q-*(&j;Yw$yKkprt}^6(3C6~ov3tbiWRYE5C7ok(}yv*p_#l?UG-_oYt=fwCdkOn<|5sa'
    'YjqAc8u1uKEQ%#`Fvv5aJTJ}|8AdxUTJYjA_F0Z4IBvnHh@CNNPE3fVnWYrgsNcXGV|pA+J*V<F1PNQ)4@ALCsat|VE~JyNds%f('
    'dl+dT)?J5bS&ebvVoC)7Q*q?kr;i<7d<JC8KR<Wk$l+(j$rFd4T|5??mxyyJ6+j6CKDsi7V0rXVOz-KKnLA>QPq+4}%60~;rd&s3'
    'YK9KqG{$5gOdz*^R{b*|DP9_~nDq|I9Pn#!2x4h8(*>;We(V7=2CP+zSMGv{5l>UG7(sdNA~o{YS@|`54j40Ll1}<&VQrl_{Pc;#'
    '&p$Ky#NovwPl?6nj~sdO86Ei(QK^MQ7eJw;OqiwhKZK(?JE%*)^gW!?Esyj^l01$`&+~_OI}iDsk8n6A7x4o^d6pY)<zs!yZHIEx'
    'n;gB!lVd%{_jViC$k@X-T=|6W#}(W(?WM%SxqVwc-{|mdd3!&+tM}*}yqX3c&VBnKe78lU*S6)dJ<?yB_U5L0c9l&@>jxgz6<duo'
    '+U1&Dts_0GZTIR`ueXOc_218xnp~)Zp3?!h>7?&7Ek=4vi@$-Nw8rN*c7~Ro(0D9#;9Ge;N7@+i^L{;?eb44dhi2QGdB3jAc%-^a'
    '0*!LBa3pHqouEts3n|5X7thuaUu8itsr~o3$ZLVu-L~siS5LOqNOq>F2d#6k{pK+GSUkn?vEo6cFs#CvE)TJUEp}O&{=|p-dt0HQ'
    'Oo+@jG6)P@Z;473xBDkSB`~C|uvY_gPR1!1SFjUH1!=R31r#%)zB8op5Oh-_9u1b56q!UqJdUA}uySHQP)hHPAeuBt6C(Dg)-d$6'
    'SUwS^5~zmzEM0kw?-xOPg8I;t%7E;9Cik8PZty<>@_9`t{}tA0?OE7cDfT_Eq&6L?qWUWtl+&+Y`?a7297APPIc9~ygZ1pJ`HnCk'
    'rQI{YOmTfnAicVX)3Z2GE}QE=A)~KL++jJYF6PT38tt-05y^Dq`ykW7*AeV%^t{SCQM}0d6r2+IapWWzu45q*h=CYF|AJafwxTgZ'
    '>1br|z2F!KTU2HQus)6SG4QT~a<B~g;f7eGX;|EBqB+{@zMwt_>3xa%keUB<BPon#k6^pa$rl!5fsbg7L*AY$76V_{RcId!L;Dm3'
    'S%%*h4hwV^Xbe^Z?70<X?1S3A`7}wY;}LI1zy#{Uz9AB4&x!+@k^}HXtt(`3YHf{%0JHdhQ>;AXy81gT1nsDI1jk_`x@!|{if|Oy'
    'gHME+6H>_cK_`-#G~xzJIsi=BZZC#AH@2%JG^cSIZl@QIEy6wvw{r+OYGs&)#X0SG4NNY^SIRxq8$p$Wy<;pfav2B5P({cadbJu;'
    'Gcm!rmW(N()Fbj`a6WuC5IG+KdJ1xrq(u}VL<W6z|F@%&goVb;V~^27B9!PZgP3mPXHA_31~pbk)BoRt(5d^_UL#~6VStgt89iD|'
    'VzM4N+`zgH6W8BuU2D!6xiCU&HAICW?{29DMQ={Vi12;%74q=?8|u9g0MqxqM7d4$AU(n~A2l#QF(*#j`Zg0t&g?NYW6A`%h;D97'
    'dk7v!by?vw+qeU+VPut#i>D%PP3IeOYPBP$p<O;t01U?1<)%-^C$Xd{yl~LtSj;$%y3LpaI8Pio{M6BBpC*q>Wf{fTZ|$C2lO8V0'
    'GP=ZAI`zm;*}f@F1^5Pyow&ikFYI%?oV2Pad!A9pKO;jkZ@}(nlw&iYDs46(t!3JjxJQc-U`a!p(I`B79T9%73~gwmlGfnJatbKV'
    'x6O^H5&@1jjTsFZ2D8XI$^c`|M$UR*$2Dt=%Erqdq7Y+PWQ>|X#Us9~`&J(dcz!`WD7%SfC75Q+X?QQYOlUIKx6FV=>8I%Ep4zf='
    'T+4SliR@A;d0-*7JhhS(u~_KqsZ-qv`Xux>PJJ0-ZnmozgF?m`bhy%H89_F)I2m)`Wo8ck94d=x_&YJ7S&m#w?9^5c4OSh2j%GSk'
    '4$r(i$tJmqVtT3vod;sfK3A3D)^r1;r^qC43T&Yp3`;5(kgsAaHs#P#N^%($>4ffChjui&Z=rKY_%$%3yVum>b=w}9;zQ6%fF&(?'
    'xFKB*V8ZLFbgO=aRJR4v9@EVM<5b;B$aQ}5;M`#GL?Vc8mNK%7ec(%_jNLbaLg-Ox_at^KVKus6ot!i!?5I!dqEF6?hQsBzn80mA'
    'P3iEeSu}D3jyL>Zk!TB6jQlq^ubx1X<>fa4zo*1>EK2<`d?{7hg1uMhLo7YSL+o#{@WxGCEciWg8e*n$_;BduE|iM$;)$atQS_q='
    'LddQreFaVBjvWitBt@V6$77sOfm{?#2gT)C=`-mYgUdK5YBRRCmC$g7iW$jAQEg{`M|F4{4hN^bnU0DLr`e;+Wy(1!;2Y(aFkY>;'
    '+O9at4rl0WW`66Dy9Wq+`dV?LU8MZO>v6tYV|=zuU#*~z);Qm+JrQd<G67x<M<zATa@Hd;n@Xi(BSwXv!g~kPdC4R#q|&j=$Oe-L'
    '$d}=&6`5mZOgok{kamFJdcNa=zY&yQ>_tSt!X|^+lx&g-z-hNZ6=fH8J$$FT*{lj*$1r`ZzAX}r4bTCsuX1_^%nR)FhN6&TV^Z|R'
    'ab^U(8>X6|bM>Zk+FNm8g#%Oa+Le~msijC0I0?P7<~C<_X(0!%nN{eN5O@Iy<(S%jRh=Gekm6*U3j&Q!Xkl9jpQ1`#ghPe1T*K0v'
    'MyI-yAQgr@)c&JRg0xU~8UWA>Cyu46AY*$j=a7YGsY0UF`iVxX5?_*;r?$xP6_zDFPr;J*nsX|XYQI;XETZ3&c{s!UG?0@SBj?`a'
    ';6WxzK(SbAwd2;IEPzJuB*veVx8!6hU|m`v90kz&=A>d3lWL-RXQW0!rOE40Z|!m19rtu=%@{Xy8=<;ePJ(+Jjz-O*FM;>VK75X$'
    '$Gh*UW90JDXF)C>K6dm+AeBcLJuDeLH^zLx35>}k7E7x9#Z0NAtb_&~jxoBHeI}`@8n2WSo^63xFij9+jcE^Wi7ESb7&304>Sw8>'
    '&3>bi3=ygV`62Q>Q-Wu&9yeP*P^R`1GF`I##3`7|W<gmu2*=s8-$eAO?qq8}uIgdYS)G-_Ih?XNoV58=(@fi(#k9?b4gg@tP9l>w'
    'ueH#tIgqNESj;z1)f~vw9GR#2DHtSqeRk2)R)zQZ*`?w2D>4X{k++%nT8A#hQ>KFMs_T;9FYqvUx7zEqyR%bMnCPIJT4}XbfRVJ('
    'T-I8js&>2C1-?m9{-?h4m`qMq?ru1o%RpyJd3?)A-Rx&>-c~tOWM+t*o1e~QWpbe+Cl?aXa<cDD(mA_ZOP+d!GL(oD{49>26i<Lk'
    'MyX7WJB^ioQ#{=Q5mJRWMivt@VM(n3G^bOU$V6W0IV0y&CY?ULYSuwt89=+vU*a}E&ZBj$C(@!+cr<yiQmd6pRd~v#A5D@wY1^S&'
    '?AdfG|7apPrUlGW#f>;lwN%POBe|^ING?l_1k<P-tWLWn%-G}B>)Bdf%%l;LnOd$ilQ6)abb39fx{AwYw(gyAYcO{7*52|nR2B1>'
    '_DkY|(pIbdSU3@W79o{@j`Gh@va(6aRzE8<mIc$%+1cnY6CEWVlN}W)sWfIB!ydwUTC%0~ndJ28jbt8522!-BHaHEcqM+$QC104M'
    'RBAe@3Z`MA>@qbR_-Z!UR+B!1b+^0gPNT6E$TFKs=iPOki>5eT$QPlq%zk3#Xl%A9L!e1u#o}}>Uz#)07HMo^8f?l;7|6pC$^=76'
    'V5YPAQf?ahl?i6HR5LP-4HQb|06p1hL{A_oPtnb(>^VjvD)>;XXM%}nioxy?GY6|V$0=r$Y0ln_IWon;e6CQ>XR?k?;llZaRF+L1'
    'vw8|Zl&fio%>2*wO0gKsZAIy%jTM<koT<?x*-+LtIgN!#<T;hn%uFeqlf}y8z2#@|RzBeF592vPr{5wbKi*a;X{_W&`Rq)#P_U-j'
    '&fLWXwlTX+AZt>s;8ZwAv9kg*D<jOz0yB0HvN;d%L(bH*{L7s~@5*`u;E}H9M#ez7{37xTDWqiyYm`8pW_w@EEnj*RlcNGxaZA+-'
    'v8H^+W=(lu(tGhYXe5LDt(2{}MM@1DV3O16y&5Uyu@QvCsZ@a~p^-w#ZlqA6MnX&y*8Oy?3PZ>O1=g*J^_n1-p{YqE@PkFCRG%*C'
    'Ihp0-r7gwFPCat!kvTn2P6cMA53};}B)M74PG;utGDUih(om-7Iz+hXImNKTtDbU4;!5D<Z_J1bJLMi_@D3)<O3PGj)mq(gk$J*o'
    'CJ)xCrTk1zAioranE>_5^)Qn!WOMaw-X9;iPCvx(WbVq$^rJk+!lQF6J#t7<a-4;9Xq*KoXwv?4wdBqeO%RbbiA@8WEloSgyd+bc'
    'nhbrIDFSDoNlLkZbet@dfb~u1DYfDx@&nE}4D*<F++s#0>+0G<D=4Al%CQr^k)$dbt0%8lPcH2z?HiZkjPse5V5-u!YNePUZYG6o'
    'ft#p<{MeeDtoMOWRO_W8aI48lXasQh=v<f~s9|uXb#5w?%AuUndCMp@x@3!~oVzYimWxyd-r94LFFq>hzXJWYPksQbKos(@2y@f9'
    'Qm%;XAg~6<ui}|+SsxH1rl+BPp_DIB{X&3|>|K8b>(^0Xn#T1vV>gf~j&C71{iw(mxP^j9+rX!xE@udXIgMa6lQci@2j)Yh(k1x!'
    ';7q1afU)F2%<`L5x<K#qg?z4>E6w>z5$R}76QmFkMx|8|*;EnT)w?dN(n<6N_nLLwB)E#cBoj;W!^5t4WN0#XTC1G|xTh&q9xi@X'
    'keCWnxsp$WT%I42sXSH)Wnz=)F$t1C0QE;QX#9UhkKaJj`j{cCxur_p0l2kP@3de)?8YZEdElD~jTJ@&4TQ8^X4X8WP-UZTMy*%3'
    '>Sn5x>=95jnaXFOq8jyVYQ|mPPSvxjaLsWtGda1qfx<))=rErJS}r^a<#MW=GgFzV6peNYIck>sNEfNqyeeHOIE9KUTg^gixVmz%'
    'o<X`&x@tUgFm&pfqE?xx#Z&>?>p6|JEt{xPx$H=y`oGrPO}dEP6;N~wNIqJHn#?0xmI%xd{`}0iZP;D9o$h4Et@W#JZF0ROIUPPG'
    'wwN*cFp>I&BdYW(m4+*`FKT7j+)<!POgt~Bd)DgN2;I}2u9YgK2;FmA_GN653X<~^`+cd8nL~ZtV#Y{Jifm_*%oXOWoyMsq+swCY'
    'R&Ijo*6Nv>zhB6tqxTA?YRqXb<z?Jt&Fwi}qq}8HG^!q;fjaF7Ez`kJYCUKhUe9JNP+%hodp?D=f{(RYp;9dc_YkDt1T<8fGw4=y'
    'Pp@oAd4(C7{arRte;f9pVICAgQ}Ib4wj}-&WF06jEu|dyU(=EMFVYYUmZ}n9j><+{1%6`gq=6(?R8H192IDyGG$K?^SjIUwk3s@='
    'H#JenfxswMD^4kI?aLVi-2MkG4wD)ste@aL-N;<NNZZr3x?2nC{%J#dVYPocdYe=&){4cvuNFq(0hdX2Pdtnq+M^+zS}g!t+5v@B'
    '=FIk0O8lu5PN{=ti;wO>1b~+rr)~~7b9w{xMAQ&*HD;w%V7gdE69X&a{IXiFS1QR&5zA+_YKr=tQ%dFw@ER9GUcIbl457Tz@YdI1'
    'zH*}kvv3-GO*X(yWyP&tYpaDeh~6fM)nepAz-|8|YWWYrQcVPhIqSiV)mD(I3bm>xpq$>M*lRxT>%v{dkBQ~rCPdX%Iq!39Ng9($'
    '`MaFv-{my_kDt?gHIrnMq1D#5f@#nC%9t0X$a*fE@7l-Hn09Gb&&J7Qq@7C6)o44FED$t$`DDWr8a88vv$sc$VY*hR)gxNBRl1~9'
    'k3yJnM&d=P7?HGPF&hppGAea@8UUQ}Q@5AuGp?Vyz3RHfTIIXc?cb$t|1Nd=|B0#FDYB7D%Z|a5<`0nom>-`1bolx&Frm)y(>s_v'
    'Xykz_m$%Zn+X>M9Q(H>r&H<4QRX9u&O&rC@!r1Ey5J|c+gec{YKQtv@&g*zgRzRhvI?e_KiR`%jE_n>Koi<{xj~<(>#tTG#t<!3g'
    'o2b5<fo?>E8%lsm>SW6F8v<%T=e&5rcM7OF&C^b|Jj!W?KgVEN=|_ssyJ5SKR&RJsmkU|CnZu2)l;y`2m)#rAKvUToG~?Cd2UZfk'
    'hlY$~v$k1YkzF4nUiP$NW$7gTKeSGM6;Kd;M4m)q!3!$zId;&Qaf-DnG#>hz$`|1~ZSba}zGvWTWx7^%>g*e|lB#=+#v;;G84Azw'
    '^9h)Af&+)GLD5)k!F<HeBsY^A$<-v0F`?ILj9x=?6&LpV&pW-<cmkfJ$x>IwKIp>w^G6@gCS>pIP=b!i)X_|?kj!L?$^10_4+rPg'
    'Dm4ZlXd%uBU4kZ;@yf>1QVGguv&+e)d@h|V&A^Xh9$ppl%gYR>h98iXNpq8K4Kc!BCNkON=HzrTn}deT&n8%zX}}C%XS$S5W{U_|'
    'C0m_w9Mwv(m`>*5+jJJb=X3DASgFi7X>Nv!6bjJ9bRjtdMY9E*8mCw-6)XPO$Q!zxp7Rc6rsvQP+HiY2Q}zxO7re)_xygJ1HnsV}'
    'WZau9Cg4SKvz*NpCgR?s`NZS7nYrNP#159y)763#Gw1uvWC2hD_?YJD)@TAu03r$Z)9F&CnAeD!oPn>I0*o)2Pba-cvkNfFd?jCU'
    'Vzbc4Or=uF`DjxE>a;dsNbv8WEdFbcs_U$j&y?pg*$MdccrHCb<k9t-aZopa8XuSBl6X9x&rV{QOg<q8h^Y|QTs6d*(sZs+#~~u;'
    'eUX-NHb9Zm?VP|m13;ZQ#4G*GL^+?>f~9+=TrQ^*D=Cb7cCrQ70Qll(5{WtT>*uD;_uD2Ufev^gvpIhv{h53`KSKk~lwj_-E%q@)'
    'uO$#pTjumF#SXf)Qf8(aL*gvfvNJjSHB+n<@y1!~V0F4wt<J=jmw*74rLSUeDXI}o7L%KaIe#P*!Dm<t6PX!%aSE}G2mq*9(;x;@'
    '#+6dfI2pt_zkj09@02syIYmkng=9X-ix>)G1URc?THQ{t=tV97V7H+a5ceL>%;XY}5}(>E=QBw3kLNP@CZ9wFt(=_zBt)!$nS7}V'
    'c(Yaj(0`U{J)X0tt_dJC4;AK`2!OolQf@x3S=UrSu?~7wZFS>L;&E&V#;hq=z4HHAB246}C7d<4?qn)Cp1(>K7!J-~ZkcIH^DF`{'
    'HIwy!KuzE~g^a(_v}{v9q;yM>@&LL_?|G1<Zl|{ykNK7|=(*o%#A6dul=WIqIXwrxHxm=FL`?c``XY5sT|R8Ptu~S+^t=@N>xVbr'
    '`s;^p{^{#;zxeBiAN>Iu#h5+tN5&D;zu*T)T`Trh;rENK6%EXcfdu;r4Db`mz>OKUpr#7Jg>JeM7U|^QWoJnh=`47^Fa?zlH!#lC'
    ')BT<+Uhc1pr`<}w(?dPt0DP>ulTRIqfdEXElG#jZhHl*95a0R;hX^Goz!3ahq_}bvRSceFv_Cb#f*N2j)))eCd_RH1k{GMY8yPzc'
    'nhE9!L-5yHlmC1omMj)hz@kg3f)D;p3I1`{gMTS{nEdOa*J<o<f29u-TQmW;f{qzzZ;TBX1_l4e<q!Y+yTAQ!|L?#3*L#-`te00O'
    'pL{l!oGF1=u`&7;e5D{@1R6&ALe#?62%|2-FT5Uxx0FRT)9o>2RunMo?PLq4*>&iK2heyEF{gr2so-81+X{;Q`Pbif8{W$T)(Fsy'
    '^Orxgx(J`!ojm@3$7sTnIe*THtiLkI8UunM9w>Yl{CK|A=>gstgU?laErc|aCLAsrv}wc;8yD+~27`1^qp1%E{!$SRjcN+zJTAZ+'
    'Mn3z?uRC4~2iERQJ^}QQLwYE{Kk|B~imeEXx?5%#(RdL@U)uN<W;B{jCqcdM)Mm-|HrZ{Xd-3ej@^->!0^cjYRGuGk!|0_%5*BXx'
    'd+`|VXk&gQV7slACLJl1r9Ur6b1^=gJuAO#xRo`p7y3SDh4m^=W?)O(?P81MKYY67RoRtT_sULnWv@IRJN(3xu)>!-#DmsvVb2)n'
    '!}BCXRZrHN$u5hHn6Z(ljNC(1RD7a}<?l?5!8?6NtW2%K8x=UW-kjr(Q+O?<S&LT^bJ8cc!tB?-nBz6@dKK?%j6v?{$NfEu^V(R8'
    'B^Dw=yYiP{U$AvJ?p4iQRI5=dOFYk+_{RMXd`rN8DF=4JIvxSe5pVf%?mB3KSF>VY2+*I+?zm<-&;ZK25pAO4bb!AZn=g3D?_j)D'
    '+M+L{i10zp!wciGkyDQ(0>x5@0@i)x7f|tBXMF)Td?!1wH|@s#z_~qqQJ$wivStvaIMgPLP@{G(IQTg|!)85T(emyNs;9W3@J%d{'
    '@PAq~hrg|<bT+Aa68*sm!MYoTwP*@TY*E*-;kApyoj*_(;#Y4CfAz_OE7!&F{H_?j`?}8Sd-D<|7Tuu~nuA++F@-IbzxEZBpfuh)'
    'cd=kh5%;#9=YDx?L?^zq#MIuO>r?EeGX4X<Q7I{>iqklZz6z<t7Xn~ZT&G;_Bcj*|!Cn9qn3$=5TQvbIaQ_Y1E68sH?@2|pvbC>f'
    '=1ioE;Rm-!&hLl^?_C*Q!(6}?I=89U5ut^G6u9nHK?z(12o<yICf9tjFz@G$WOOZcE6?Uy{F*nqq3d{Mga`%5(%SObvoXqgdR3DN'
    'CMUmj|1ReI6%XFJI=pao@aC5^I^THGmiJFaf<;$OSRGbnQ|MmQX*Ifh(Mi8%mjHeHNxugj`Eak-@qm?Mz-yhS55y>Dz8$=F4|9I='
    'gm6!MeMK(c7dnk{%mA70J41u+db_7DsR#oTvUC)_9u7r(&&3BL5p^BQDlo@)!EMMjBA6ZxTy#5Vc^ZX4b=Ahdd`Kt3PtkpmF0soO'
    'x^Cw<zQkKhlG)Jn3CV2DJs!hVHbipl>o@<4pgH*6C&Sk-ViI_sjaZVdZEEcL++K6lg$TYM(?bX09w;B;|31HpYX0n5DGC#2Br=P^'
    '3X2rfJ4?v%btMs!Z2YVm!MCZJNA^<V_8wjXwW3+DoGJ&egqpKrO-g)=R?jT9xUEAjg@$^dEa5>BhCM_JLJ)#l0Ghb7rD&P|%$aa2'
    '%#%Q{$Rp0B_2pGtQkT^atF`KCzq!^eFD>hvn{r<9u%PGYyQ*cE`LvtD*D2g%C%A5^-S4i-_lfOrGdN0rWmEj3{h>t`ABSQquH8tD'
    '#|Ow}AGBUB+yFkI7K+j50XaGulu`<LE;qPzRqzU<1lERt=hlex>;#37J<m2{iMkT2FT*k<$t}7Ht1-Lot-B}T&9;v!pGkMBWwZSd'
    'S2E*+2`Ng6WsAY5I}hIYQssL$xd~-RfBOciDud7N_`{O%Gr}`(NcfNrx6k=7v5stgc;Uu_iyw0yaVgq^{gQeUPgt)5{k(Hs$tg<N'
    'z6&x#O}*Kn7~XgbQ;@%VNojACBb}-YK7q--er0&`oWdA>I=?gcZ4fitbT52s6u&6@{33)T6Bx{OfBgn_ivUpCcya#=czu=Bo_Eia'
    '${A357=Sv5zupS+Mj`^XEGA>1^+<?ql|@mG6`Y^~O!2g0LH!<iCp{-$#w|G`8^c&L%_b1GTeB9eY6*d=a*4QM;C*;;EjhDpSN@2@'
    'Xp&piRj*M)Wzt~c+funVHqO3A56HfI5p&xA>h|#ZIV6OgtAjT#3#E2myF0vaZLG?#1o5kPXx&JK<(D_a@XF5MgI#;M4R7u|c<1Ms'
    '$A08Kz^ef-MhqJ&(n9R7AO7omdg)*vMAEbJy?TLsY52ighW1r4^#^P^p3pa|0VzsoZ^<8FVIQVvV|oJu-52*#kP-P9c*inw$4o-1'
    'V{BtE!VzqCy!8`w1z2jUos^8a)arMAo`wo%9psiG@g$Im3oshDx{*D}OVDm`xFB9Sp>s(Lo!>1V?sS~Z6b4|AyD6^U9i`1v4YC)V'
    'DbJr-N-w9#C6JDH6RDrJyk;DOcuBR8OH*)tDi14$qShw>`Gzta?q^O9j%ZqGnm+#>J3fgfr6m#FyD6>+8ep@9H`W@h4Yw9sh($7<'
    'i2WAO@hijYZ<*A7|Fa!BdY1%#2gIXL%K5A?_s+DWa0wu1{oS8@R&UXFK(bn+R(sQtgSN~vwk3+!z`pipuz+El5@6H_%x#ET|1o7d'
    'U_>Vf!D_}9V&Td@MtARjc0GtU%@}55es3U?fyE%chF9JgLYaLjBMN1x7W+c85+Nxy`!Iy1luU{sPz@Tq{TqaM_<@|Tug`tN5{TuW'
    'h4esm)GU}cMHx*D4!j59aesy|vkXKSJPo7v(7Ga$=lwhzoaTHxspL;JprtZffAJ`+hYB|FT})+PE>9<<ZirY!BNMrO1guQh#sr4?'
    'Di9@r6!POem1CGRlwD55@b+Cm;_!n@lqmF2dw%%Nm-j!1!QHzvc>5};Ugs|kKD;G{pZ*)t+=HFlgFoIj5vOPa6TMlf*vR=qkkhYD'
    'CadzK&YK{}laia~fL<gRGJ78dsgU_tt+v-GcEF+T=@o&FCQr1^z)QT~lbcS9OfiiK<xmWO2tG_#7fztAK*{u)I_s;{Nl!h3bArva'
    'o!+Xz(?@uBuvDq$OIQ{mIbIam!m)f&WOAaIgC0aCJ1w$BbXymNtSIKibXLq1#Y{<*;D6Ji2rrAGFe7HtBA>-F*@DQ={OCA*D`k&m'
    'vT0G85t)1enkYfD8TfBnWHRs<TFRuMlYII|$1~K&u}q;L;A<ZGgi5)b$YtQ$^o+>oj%A7kk%i_n@G&j2)S}2?qthZ+fTHj}_yC~f'
    '0NCjafDPcmAAoEc$2B8L@RWzA5;T;>kz~`;0!Le%5rsVVloy5Ku?&<eKo@|7Y3K|v0OQW40o*L&1Ug1&X8^)945NV9_|fq!RLW##'
    'j^#1{QMw4=z(BHjfT@T>6j?w>CO7k=Q;$r+Jj0ACQqk$>yyj`I=Nd$$Q_98E8t6uaGogi4E*D5o`8n~Woqq?)zIy-jTWATj2#<DD'
    '@9ls%7+ku<Jm3JZJB#EE72I#+&iTQ`bBZOtxih?t>aga)^7uw=G~-KnX(@^EJd&J6Wiy$?5H8C}&x(|SCuMRABl&{|5*LG$#d+&t'
    'DpF{<q;(ccBxA88)=kFn1)X@93%}cT{7iueim1mXyong$7C+9%CipZa?qS_ARyWN#gi%GQ70kYtyk+8A2as!pG#jru`n(1WT3*vQ'
    'n2Et-jNVxXI2u$$wbzvA>39o79-ILPOQq!rOn%{iN6Uc!Ig{q^h(+KlKtyT_;&CW^iQ<Ej4gtx!U*NHS{v#j&Csh5G^Qs<kc4<mj'
    '_9+Y@an7d`*f#DFVn9R>-n$Gt+|P$^e2z6~5A4gpk8VA9^VWkm?#7a2J_e2Vgp09Yk}>H>sZ}~HYtWo0*MKBLX;iRVh=)#>0-r}n'
    'E8l@n$IJ;xEi&lM)1OG`<r|hj6MxyS&(~4n@os-TNw09<(O;jCEs-*$I(eeiLeNyRN%obB5P17VFiRjSjV`(Z>x{AzIg<#C!ILz%'
    '!aKn&JayLJd@g0x4F+EV?lbresu{kVC2Eq$C2<~`ux4^1Hu&9Z<WA}<bhoeKFk=%wS|?)nZ(ofmN+xRi`rJL~bPD@FBdQfCE3{iN'
    's5QvL_<UP4tUcGeoaZH*?cw&S4;liozht!!d%ShnF*(>YdIMu%11hv!<_?Xf<n6_g{6l`X(mPTxqmebF6R@m7Wv$tXSl}FGi+fTm'
    'gDRT6x@S0FZ@0{Gp_gKq1sg;1S!r??fT14c6nwA%nQ2VK&~t#Zpd{HbgX=q}BP!<w_+@64)0x{PkkGJ1t!gQwT9PGjzr_wG3o*<_'
    '2MuC6w4jH{0tiF-xhI_<dYIfgrshnwpVg33qG@g|(p~85bJq}D5Fe5hCIAF`?vwdtihIr3F%>QiajJ5iCpq41veCkrS4pJ8Wo-|V'
    'e5SQAnqa)s%5Db5EV+Y=Us~x5?^Zgpt+r~e^l{a2NHi=bmn?{stE&+ya5OQtwRIDVg^rKuCIj0j5CZhsRP@J}5ZL@?44qkK*;u8#'
    'p(HeEvlqYo+rWv3a<n@$kIG=jJ;9xfg&DaNd{0tlsKJHL2cPjS4>o|rsqo0$Lawqz2NomxX`044WWky{`(j?!@)_Q?6&IOxE=vZo'
    'MXW4kVY2HZHn~>jjhZjsA~e2-VtrCg@f+l!14D`C7*=yeHAFL38p(eip0WIm7)Z>I0Zilh@sEEjR1N@)(2H(;--wmOX^jAQ?BTW$'
    'TU`DB-fpgR{&GvK_5X6+Yy9Qo*sMah5efgm|NQcm)bjVHK$%W}ikH+1-hr5bP}H-UWmSD5)R~BfyE~8oEW{#Jl%|6_8~Qi2i$+yK'
    'Uh>#jZK*3BVP&4&7kpjbYKX7U8Jj3`KhACUobDReR=ae$HfTEng;_|>|MkPSf2ppn3|_lSN|XBLD?*sJ-rTgww&r7oP7TAwJxf3x'
    'K`n&*qVU3TKuuaZlwXM6d(1}3Xv3)^=v#t2pM*c1IC%1i!yf<?;|t%&+lMiuFs8xf?HMokiHSM9hXPwJY3oIH>g&9uR!JXqYZoWi'
    'vM<n_<WHq%%G&%-&z_C1LH(aT_Lyuup`4xDV|jAh!WjBW{_>)~Q3b{K`tT;88Qx$1SAm{EZ+uQqzx=hpbEm7<W6MiFT~?@cXeMYj'
    'jlEG~TW@6!nBVEF1IDQK8s;}!-Tn06By*=DthaCAVFVsC5p*a!fZ-2*ea-ZxK(r7-w|GiyGbygeIh;MaBO1NEMMGveha`xlVJk}('
    '06bkJ8N=k~A2v{v)-D>aX(`)8x7X>@YT=c`H@N)hAGlPFhmre=b_WkMs>TA9MliHlLZJ?9bAl!@y|FN$2rd^uS8gH3lYIZPFXaT2'
    'HDl*D<o@-=W!(EngZbdq-NCgl$-cL9{lU+!nYQ0GHl`T1k9Y1u3v_}+rW7)yD~D&(J~|61K94#87TA47Rx<4LHX+z2y>gH~76U^h'
    '!M3!vJZCsiAyO1ZVJ)L06+@3qdRFRa34^3^B;g~dDjId~Tp#Y<8eG5O!^tTsmQtw{%TLg;aPtfcx&jN@S;{V_SXse<wNA&4SKw8`'
    'cR^^E=QTmL;Zst1sNn+uC>dG;Iger`(wu$aV>}*2u%zYv+E-{1ho`}B?;10D|Fe(bmvx9P5Ao^ph(bkS6e@Uu`O5~?GoEgAdwQ_D'
    'V`*tyiqXxXzGkU4iEV9HkqeNCMxD9Pj@D;ax8J8mapVDO2VZ&#XhuZy`32SEtmLssAtT1c%yl8o714`bDjA@z;+Q95c(Fk?lrV`I'
    'S=0qQ1_>QOSOZi&#J+z0Px?HGaWy+i%iU4}g-;w!WJ=|i!L=xQJHi|!MTZ6kt7R8rOc#3j^U1BmfILW3YgwM^BH-wqK%?jRP)FI@'
    'W8!Dyz0g&!=7PdVmYRo-wat^e;dFiH1!?se?e8^b=<8D1vRvQ~HyYY4QLjOIhQ*41R7yXEMzeb~tV!knK)F1bN$A;;k+Y?|-&ag*'
    'TG;zN?~%UeRA*sJU$pJ|ajR$P+x9Futy$r!{Rq|D+y4vTTTDp'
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
