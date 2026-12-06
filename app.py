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
    ')a@Ju;n8OOk1zDNcur)l(dSIYo=?XpGApi3NCr*N)#RsWU5J`wmku?$>{ke3u&>%FiA$QF=!p3L)84x%w{;wgqQ5edVgoQ2K|D!-'
    '6v!(-Vry^7_K}qMCKQje04$Iz1OWsOQ8dLW*`|FIOWu}a%cf(=Rw{}mCrU+;X-7Jd&#g-Cm$>euiU8~86K+3dX3cs4B<&<;-@4g5'
    '7O~cvM^8_8Pft%zxBR{4V4O?&P_-M2PFt6<*AmunZIbyV3bY8QX~F=|P7iG_YwJ<fOdV+o?<WRNz4v?Kii9d-3h6`5=YX2l#8A7C'
    'Jlpg|QsT4C!L4_9uYI)h<yDb}zx_8h(GHu(^Bpwu-hI%&e@zTFZ}ors2EN<9xIOsn5(hg9g*$@DSD}tV(T5~q$Y2|14-3lm2yfH='
    '&_}Cox3cs@G#aMmVeyt93V)EJVf`2#WQKK+!4AIp;43;_kX>xOI(Yrn19y=f)<u@Oxc-jOg~H$gyT}deA}7)Gmgv8>tqtfLuq+(B'
    'NzNKD631(m{h?e6ObxzDd(-JVOrq65ehG#GX_4zco!-8+g?4Wqw;8NMa3r^MQowgS$9e589p>M@1P|;3AmT4AjeD2SbZ9rK+nUw&'
    'C^*6=mniBNRi{G(Xz!CN7JT^4;7$B{V|#G@=HUKT|I<epta9heyMz1NgPX4oZakn<yf3!#+=-G5-+e?O#jafugSYRn5&whj{s*^Y'
    'IqYwjGSXr4@7ou3R^r!h?A&`5<2HQ0ZDg4A#)k(KU)-eNuaR-XXkcVk(U16|J$tmf<PG=e1U%uJ{@p**m?iM?tx6xVg_z*C6VODk'
    '!784-y|mQi!!~?`{}^c^-f}=HH4^$gloM`8*j*APEm*wP=J?}?rtNO1?Yocu@+Y9s!7o1-@$M4na%LAc-h2~l&7N@V?%vHiZO7j}'
    'O*Fucp{dPwp&$Z(0LYz&zhycWN67KK93XdB{2gEzY6QG3%2M|3-N%~03!+XDhxIvt_%#D5qT|@Bj#C9Sq1W20i|3lFzApOrJ_i>3'
    '%bzfe+3VNgFObbUn*#Q&ctvOe7ggF6Pk@>QYo`apa~Kx8UKOA`ARrO_!h?@!eS!k5j(Fe*Ecf8v-~%sA-K;<llP~Bvk5P+^g&|-;'
    'YybxtQ=!;6ssNLLC7yIDcCX`*5Fu=GqE%cjBujdDr%$ilr2{x4;;s~PhLGGt=z&1W7y`@?MEC+g2GNH+e(8Excs=Uh+v>mbk-ysR'
    '*5=@oyFhSstgVF^@b~VUU#fV7(A;42It~=05We?&(`9}13}{Hj7?9OOwdr)=7ali)#26C{&fw##yIa@b@tcdE&H3C{6!6%RU&>%1'
    'qxW9jq{+I=+zr*LByWhG;mKhU0c%=_d!SCRg*9%#=};ZuW_YZ-%QXGEs;Jn@j=%oV2?HFw&B1OjuWd=9^45g1!x)I$D-&*K0th}q'
    ')Pk6nvNkv+0i>!HOspz2%6S8n(UNl19U@lUSr4LBD1nX(_c;O(HOcXnAL06hAYqaIz4r;oU)&;Q@~BD$Qyx7x4*KlPx*at)d(A}C'
    'C>{WQDBgz<B#h|B)-<)G2ogtud}DA3vBtIEgXr?nD7pNZY>f0cEuO|!kUn}$VZGTo5mztaO=nJgbK^?l+w*)DI)aJ3v_(kgRiS_T'
    's?u6sXjk!sT0GxdDZ@e<R$RC)lGFX)4Q@ZMME~6_`0Gu(<ZvX>>zjjzTUs-DZEN@Si?D)H<x5+NmY5qoXh^=@_*!Z)<ZZ=$2IU?x'
    'FgE<&EhJXx`XumBwq2zjp%eKA7Hj$L#v^o7!^RJyyIlGmP_d_?5HQ~3@UPLUTUxJ8=}uR~$&<@luX5h6?h<?jdhRYIMy-|^T_Xeg'
    'r8w^}y$18%FKW=O?a^LVR{%_srqec>D|o-KIob=3Zm+0o6tPAF_KHhhd+Chv6Tf#?o%&uNW;`5b2#HXs(Onx4;4+&sep1^omagkW'
    'wjNRgLZYUB<zoLU_}?ZmI8D1GvhnVcCi1U78hi*e`u?=YQ9`^NIzmj*&nYYxl1OPwWGs>8z_^zNA3b2cm=-WH_|&LcOw!?sP%{lx'
    '(^R+r>J0?wv%4TR#m@G{oi8@Y%W^vaAa4qw^)v#8IL8(uA=~*AY%Tzv4{4nJ+m~Rw(7*k2HFjuh_ahKv511XNMTQ|JkTU=?{F@6j'
    'yf3l(`VCqkSTuQyv^crut(36xz`~2%4K*aoC&h$#&S?h={add=%Po$Tibcszv5$De!JW5n%PqqV3)qeacCB)&I%?-?Zdo(?+p>aG'
    '9^Af7Gams)wA2m>ck=4mx&|sWQjNs;?z`7flf&id_U)bfS9FBtZPDL;107&T>1%XWWdI7F`QS=)+7<Y|)a|x9(-RY`tE)*^t-HOl'
    'Gu~)cn$2a`NmiOG6Apk@oyh*|M=w2<M`O}|0pySe5L6DpFWiPuNxsMRFTeW`)TTr+<mX>;>Q1}4;^46?ImF=U@C?B2w#rRF@Hjc1'
    '%?PJaX|J`qPIa7)$7aOhTD#e)G+Xek<yN}AwlnTF#^ui$vFeo3sM$u_L))o2?Y7fyHGyo_$W^)x<;I(B7ta${L17uMKx-ZOMgdsE'
    'Bsvu|{Go#>q0C?#zY-gYCH_Oi`ZQ>3*GHh}!VnaFbMXd6O}+ND$bfhg`Sf7>l5c`RYqrG_j4XNrY2H@Rb9?SwDKK+(dy#y}lqVwK'
    'r%vpSu74OIc=kul-Wg~_#h_*~9(>4TY#X|{k5@<XM%K`4S?g8p#s^=$Pa83!Y1D4A<}g7$v;^w=_%H0v=uZRxU9$x2B}w$ZcTeR~'
    'CfTGMHl-}QIm$kA5JVn->UiOFeYIGaJhneXzJwL0#Y@k5b|-WC<)r&@8XcLQakcXRHVdS!`KL%reZ$vtAG2ggcsa+gQ@sCsF}U@v'
    'fxMmjuk-d=>w<Fk!XD2kr&yTLRM3JccK&pI@bDvYOoh!dY_Z?}Tnz60kHNJ~FN5{B6!cj`(6ix_!2aaj?=I-Go}dp;!Op$w{Wq@C'
    'kR)o@*VaoKpsx$<{P7+t+iKIki5|~`%|Ch<iNwymSBd^V{5_d7q5ic?910$9rbq*W+=k&|zIn^+*du8F1@rI>qX(ZF;o=#3m<^Ew'
    'f0gkfeFYAT!Q8%=%3<bZbCvXfJA)3l=-sN$8PH`UFc!68kX26eu?ZClD3UeTsaHErH^d0+sXhz36e<pbn^$-4199Kq-hK5h>Tz$~'
    'qPyO*l&P9wJh0iLbU;QCF6erMQ(5LDA(9ese+Ddk5qIFoG#|f@rltO8B)L$R#Zp(v;`H_-EvsbP<@P~3lp+>YP~5?z1^NnT5lSE4'
    'y7(QNH*L_WuiJNE!TN;yd-J^k(E4}kf~5`l=6j}Z5;LYc6vC6YKC4L{C01E}&>-kef-<%fXW~sJAORF?I9uul8^`;(i`GW~jw3?%'
    'uYMk7HH*m2LB0heMVo{PH{b7E0fEVx)q{sSkt}LllF<I>UczCoA9>-R)@;Wy5x84Q&$vfRxfyqCOlFoI5fF-5e#|wKUUZv_i*+Z?'
    '7dP>|$8s^jpUe+ED#92Z?;W5m$}cV5{$YsCdi_ijL#YNMuQ{Dcyqj2;0eVh@zSmfU7vykfSDg67{NqPw&mLZwShOm5UEu8D$0@@4'
    '<Mv8xhP)Dv@^ih*kF)%^NRP3zhhzBkvtARQH|8rCddTb_a~nni&~2V*t~%|fY`iOBfb(C^o?ShAwi82$D7Z+n)2h4O_yoKhn@Fg5'
    'El)O^b;oY#C?o=JbkGG0zI1Z>nWxSif8qJlrFlTqx?2S(SC;@{QrF?ZJRjr3qiqVbZXpLwBL_C!3gNubZ8tGEKHJoh*KT}GrkW84'
    'QQP{OiNyf~5DKyWGic}KmtPK_YCt*ifQ0YIyD_;ntgnf5zPp5tG+TUyWB%-6RQhNlK<|@(oAR$sNi{k9*R(FVgf1`uKZ_A$U^;do'
    'QL7K+P>aFxA<G|3s^x=y*r|yz1bJd0T*_UADLO?D##9qH=9T73Cp09x8yJ#<i<+gz;2YGMHzw~q0u(Wv6I?qed7$sqf|MeZXn(kf'
    '&(MUl?~NK<$aZed5tTrTcxWWez(C~4p2N$5zG2V@H8*!2lHu{jmBD3<oI?gmI@XJtCA+)#ECsFK2Jk1>M6K;QI4iI#96A9145%^r'
    'hR`%-f(|&Nplyb1qr<R{JK%EL?mEK}f2=E(V2?bUB|NB`LxAQI3T!&4@SjafR%knW18$z)ndA{$A;WGLHp~G~i4H6u$wvdq1vT$('
    '$=!}TGvt$#M><L~t_BMP9E&<iY@%gdMw!+3C+M`k!N%*Id$6zAx{EsaZyp%-?!5$Ev`Gxn2FrT@E!pl8VIeC$;j(y3(!d74m)P(b'
    'A8Gsb)g|6$DT7f2cZZ=N+Z%zC&II8>dmI6h&d6ND=}g-Xk}RTN@*6yVd#C^IRiJ^<Bou|Ac4diy%A|upWzrHTG-k>l0ifg;4U~++'
    ')xUg2WYRuUEE*c{vy_RQ?m<C4)?4hsI?J$zK$TciXbd8cze_MPIEQ>T-~j|B_BV|$RJzTw)0Tvl3Q<-{;tI{|@<))kQszu%Q-~*?'
    'I&CqJW-+vEXeP@h<%u-xRzV@&=0huw&$^WCRC5_0ISy`bnwg6|F7r;JWn<eyB|4TnsGFOx9iv+B-HT>Iym(DGXf&JEy3?W2SN#i='
    'BgGI%F#21klo9^*)?5|wyO8b8c}RO{X&if_({K2v)1wfHcy0^oojB*T%l<=JJ*OH*x8q-J)GRCL+9A~@Qj3!CsN>>D4<--TvSR?d'
    '2Y?Dg3S$zHQU~%O74@M}NDS&t8i{Mt69I)Um!|=2-2z!_g${0^DS5JKoZ7NqRTz99J|(hG@{`Pdeo}tS26#1Ejzg)W2m0<iKSz3%'
    '9%6pC2ZdN*?a%LdyIGo(=)==6^wp++)s!Fy=Y;9RM?C?ZYcCB?Pldl|GMSu<V#;XI;I!LKQ#9m~25U?H-PcM?wmn*jZ+}8Z^?JX*'
    '*W&xqk_!t-2V*uhD&(dmZ+g##R43M7U_XA&ne((LHTv*tr(=Ey>Q=#eO3@;kKx&4M(#gU{(275qFsgfKjRzQBw49KieD9&4@ktHT'
    'SMOVhASmOxm;^eMRwDE!x%Nm5A1DS0z`pPZ2u7?1TVD$dm-mcHJCILu*^^HJ<~GYjsxtE2_vWkeC}A(1X8$v@#weDqBkW(K#3)h`'
    'e+a$TRn(V|oDG#wBU^HC`@4JX&d#5=sGM9rNxEtm8F{2^x@<Xe%M}o=2cIC;?=ni=RgY5ZRgWG2KHgVK?FdXgE{m?V8JaFoh$E(l'
    '<kQ&(CbRGoYg2e5m8m{XIW8>WoNoc#PBkICpzNr*l<0f1+jdvt2}_WDvQwHjlWN#4w~MK8R1+L83GFuJ_}uir*^QpvUc2yp*y7O-'
    '8r6kkt+rc--)k389lwC&c!4#`3#Xk{7Y|(97o>`J;rZq{e(|(Zp&toodtx!6GPE*OoN^72tqsY5HZk#E=Z}s5cwr*hbvoTR4k;lX'
    'e_TVIbU;a2i?1{r-KEkje)h~xFQM5<r+A|xiNt~mTcU@HJL;F*?o#~hVVLy<+Yf^vvG9l4^GwkQ9d#IJV8P6f!v|>|ZW%Z>d(Ed7'
    'W+M7Bjv2|<N%!L$7)Aj0nc_;N5_jf*&CqP<>2C5_Zq#g_JzE`v8HXusR4=rv7XV#2Pp-n4teObI%Ujg5hsR_A0L>aT6J9Y1owPB='
    'qK@`ZKe~KFon-vwPa-xZ`{(%DWHh&$%amcFxjYy9=K32VHXV}@l46N5w4_q0gfu$FsF}oAjIGTv72!qZT*ZhkPHBB(MwudY0+~)}'
    'mcPzpa`T1Kx{cCd!6Ja1>U0eV(y{1dXF5e;RnR!S_*4&sN~2p!nQXjxiekZ-Nfhv?YecqJdHTf(nc=6A%0NR(IO$NDo1cWPPuOMg'
    'y>&E2D~RSi6E)}D^qKV+pKU^qaj3G9pd6ow$WD@!BZ{QP=6qku0Z*)SG*I)Zy9KM$Etv?MLG&zf5apKcfV3#=pv5ua;SDNDUK$^_'
    '>*evm+GBzAu=1>q0%^Hp>5U|1qo)&^Qpr=-=CC`roBUaV2aiX@KT%nH;XPS}5>Xw{7revr<`;sY*2OoBVD{KfM8EQYf*U@2_$Zxt'
    'aEcz`V)!D?xv7Q=&vL9n)ak?zL4dca4t3K_N+L|GBd0>0QVAO4wI~5~uq)AAhDuHyO}wg5hYHQR3%XDPboQAIZd#SqrAW$jb=i(n'
    '*I+121<3Au>rgmASuet0A}lNRy>+~6rjHR~e0l)?7XwUf#5~HwZVjsAPB-KMjYj5#fz1ts-bA*47S$0Nz|l?8j)m9<`tlAZFo&Uk'
    'PH7G>*@8yNg$ooI3+Kg~hPgN$pkR&zJo~}l-gE%p;Y>`UkmD%q3W*9%-=QK~Ai@ZxrJY_Nekh#+yd^{~HR~W;;2WmyA#<|U?AVZs'
    'Ea3r*33NMn!dz970A`C|pmS*A*cdXATiu8)(718-7E0YEx5L@E0g*rP4!8m&Nn>NV(CYwP8h0SLOZevT#|cIFGXh_dH)`=iR3K_H'
    'Yj|r<MaBCAY-iuaFqvN7W)cRHQ)R2c+!G$PH<w5B0m};>AF0#fL*W*N*TuUEd%#m}&;ISxU;N6GE2uakiAjeM&o4!WNb@{rJjav}'
    '(fTEkBq&g$5TA2WJCtJ%=$BZ+3QWa@CwcuW=jHb`W}gej_HvL}d<x4`FkFcv9+_r&T&IO*=_n*Cp9((nW)i1&8^Fj!zO<0&K%^dm'
    'hQk<f-VIB47j#a9^h|qA*o(H?@I#3xP^;ciy*SGR2<gNSNg2Y3T7Xqku$Ez`&%^YIpY_~VeEvc_5Q6|?2XINE`;w;}N35)YHrDCY'
    'VPj`D9#cx>2=zp}-<V035R@6I>qvi=c<`t@_!;LHr7Xp$E2TIe2>fkhmJT2|=|ivXj4CgAnsnpw8qiPwolV1Uo@g{mt6RtJg33ui'
    'h7mMlB}Gy*1Qk5{h-wC5#Hp2D<sqd>`i}2On!22kxJXr*@Rz2PE*OYdxu5@JhE_hYPgur-zhoPGq}B4=lg#<XKKH06J)!(LehHg%'
    'KcR2a6h<1;zY%UYj|rwyF>pcOC+L$Le**Ky%lfc)fa$c`u)vEoryELTCOOMZXx1vZGg>3}`9ZL*;-WDi5g?PWf*V0MGEk+bKtV&p'
    'x{?x*yV-~S%v%lER}58=v8A53+|ER6q;ow}Tbz#f)N&lL7AF$a>DU+&h@!|6vxGNnnHwD=QFmbyPP2ngN9~)axJ>mIApK#ukurCE'
    'B<}avk@?&99@N$^1TXFaM+E6yH}b)t%#;J0PRXIAur@g<ajAK?YGL-NwFPvl2&AJ5buKLt+%)5Pj1m{FNeLvsNWsKk=wZgI2VIVx'
    'J^Zp<85bhz%MxAY%7tJ%8{Yoh>~D@ArU^kCqXURy_)ywsy4|%j1`vfWBSVPdQPThPoH@$H`4~g);x)_YsG($X6EfC}IFe20Yei><'
    '-(ff@aU_$=W^z;V6~(d<N2+Bf=hWo8@*=#c<!V#4GK;Dw#JVsdg$gfJ=!}pNWVl-yc}`HOI$^}?5MKOGHb-IX4Pk`)WCyxNcUtJk'
    'HXOOe$U(}$B<)s9^`>Ha36Q!NTFit2Z$Hor6_`k5xQG{0W<3byknl$ejqqbKTc}iWzEN;a4S!EL35-8F3kMc7Ay`TSYCWt8?@P=0'
    'kmHbn^qHcFGUO`wpP*Qx_y*&NigXYYX$m>W{Yout-2+a~mLJrjY($TVBO~g8h36IsZU|n?uquLL&rvZBt|C+zL0ysp`-qeb9BP0)'
    '%?2XCOt%eGft!PA!I|Nc#X^FKF&KwNAjZN|eZ(m^PHoBr_(-Oho1AncnRzjC!j<<Jv6qhqdPf6LxCIY6Y8Ijc3`G%9E;KcT;Ed<I'
    '8JCa{3v*9KzNkvES_HlqM!BVoSP${2H&jim7@1Zxl&p-IOain?Ig^MsBeR@{bTU(GW116>fIU8COUOZ647Qgy30EVHsUD;%5F83n'
    'RMZ;IOi+w@P;|N&0w3_G$t9bs6$*?z8Ic;kssM=?4ONaMz~Q=Z-8Gn;!*tSj%#8zI^oR*C{Y6uySAgSwQVD0xDTCfSat;kHqhMJh'
    'm=tt2;LY()%dQaClBr3>lgUoE2|LbpVMf}5`7Goa68@~P=Hs(8Ag(+UX2~k7I!er=$=zRVGB=fz)yxqTwUkJ%ICjHTz4@BPtYg(;'
    'fNh3JX^;L?+;eWxSJN*xWjM^CT<mL1u3ym@HyNxD21Er4<0ic2?=i0IHuOwTBC?POA0l&(RLa%7la4}%5-z+v%a~+JtD`A6=U}`v'
    'Qqd^1sx;Raqx4VJ=%G_YQjym~m&c$6<E0Bz*<6mP%x#3fmvi}Sswg?8-CSvPzl~rDiV=#k%ph^2QDin%E7mIel<VHSWcDOP+2g(`'
    'M=Kh^5VqDH6!Z@w77PQe`}L721^ec?;%l_)!{vhRj)iM3fLc$&d85ciqt@fBX0MCpZAJ#J$|UT7T3c<0VzNibDZ4f$wdFm9Nzu17'
    'Gi@7`)NMBFWxG90q4NU63k?bp;~vf0y{g+p1wD#Jm1ci18XYDqGf|LC1|cD>Y_#60h7=yN*A8Z7>UBm479|4m8CWeUA;7$8?>Nr#'
    'xFSar^qitbDnVzp!@&M&4`gy}ZCvi~rUg;Xc-iT$I!+@(Bj2|y^fPW7gCZ_O^DBog93QgMhjnZUw~R8*i5z`Kjh-}Y4F9Zm3qBeu'
    ')NG%e3vuL;LfI}<oKZ3&Oj`j>qNtd}fW_PwsSFEYh+ETj8x*_Bl3TBOLsW}2t67-rMr{I(DE308=^UbYMC>L*A*QD&Q6RU>+tq-q'
    'mxmT|7aC~O_mMV;2HB*Ov?<~;hSm)m4RfU%v8buKQnlV|`IDu2*U7wDb=zzenigE#C<J9p3Y8xy#;WjkA|5vKdcbOD>RTLg9<~CK'
    'L>H&*5h6{cq9!9}PR8DYR_**N!1uobeE)wuz;`$#FCo!SUr2{4U28F)o}BXAKKwDZ%`KgZs9h{%oypWpxY^*&*<WFU6P~E9)02gK'
    'ZG%(f__N{cFIIOpm#-BII#xGmXgMQRH)yN*TH#-@y8jic`(LrT|Nk7Tdsu$t7DvUFr#wzu2kw^VEo&l!?mMU8Bbt}!TDy1&rW>A&'
    'xZNtU7v3no_6SoXa-=`Lc=O5C!R4D2)P+m!-2Zy_!!3DHcjt@E-Cw@VF?Uq7z`@&hgc;wZrH4Wg!b8Ij#wKA%BAhJ)QN8VQAgcFL'
    'bM-}g(czfh>_dmoB8>yr=TN76Z6J=0!=Vz);4tAXjlMF`ePsfD5t2_DG15=tdK2jD=md<Khks~%T%3C5hsU3JNj&w!spp?LH7$;v'
    'c<I=WPKzHNKYjek6VHh8ajaou%I`pKP92>+GrN23%faQl@?MM#oTMYCM5OgZ<x$cL2iMjSBaHA&zkURh=4CO>nsN8MF!8uN`eTXJ'
    '-PxnOUd}?huv{P+)1&z2A~g7Lvw!a*P*FrUJ5>*)eSOVe4d`uf?`?{+-T%#l5q0am%5tFUFSjkR`@zrQ?}&OGNf-fW-@J%<K|j7|'
    'iJgbn2e)sitj;4E;%jaGcJLCy_9cs)=|24Zh}s+}ATR(5{0&Toq2BNU|K(ew5a8CFQ2qXI-vHdb_SJ}bm0n<`D1zYj=+2gGlpkiT'
    'oj*R<qlz2s=iweBYW3>%z_eU`h{9=PtyQ<P6zJ&9D}#@(S`<g=#-q`-%XPeB9z;q1D~cJmd0q5h-5lLO7Z*w7ssIc(H+SFsa#+O0'
    'V0@(^yeXX*HKRxKraYtxbEgi>&Jg)x7Rao!Ui4tPs>P8K<~Xf#c*tHjcHJUg>!5W37!NNIMKm7_$UeMnj?&F-%cvdHwi$uU-*$A&'
    '^btL9m~Tn<W;6s}tKm@Z!<$_58Z_c__#0ePaTCN6=GGX|o(#9nR7j!L)w&CO@YQA*zZfDxqPONa^>EX{xYZc-O@_vWekf3@CGVqK'
    '9H7?{9PAeUVvO1$A?oB!lV{F@j)8}g!!OR75$OVP#dJbtTKRaf#I29FY`%Ex*=JyF=k+ldhK$Z1{R#uVO6x^$cr-HK7kL&5AJc>1'
    'eoYS0pbTO3B_m`Stg|8YA}TpbCLBvn;wq?a(FJ#{H;J8l*9O13N6D!9l04oSzD_}IqgMVv48Z7Uhrw`fv@w=WI%Zro(q9gnbmEcb'
    '@vh<qv{edN^_I~S3tt>Z6}Ca9OuLT33A;<;DIkcXIMZBdw()!ys(QhFWLwYKKkYTXx%g2>lguG;1_gz4&cSn0ODsVt6}M%@UWQo~'
    '!?cZ7-EJf?;N}UZOKmRM=de7nF8YyicNPZM?AU7^@wDqKHj^HIw4#T74CEHMXj<Z=<5E=%yW#XW3UG^CKZJva-rJ6jg(A8V1&6Tb'
    '6HdbxfaVrn*K8BK&o?d6XdV(zW8lw^y4V8-5sKE1s1c}y!UV`^4j&OLyR+P()^r%6hIrO#uh<O$&29*41-@@B`M`z_MHz!r!4%k4'
    '5vf&K9^5eYq<97|4K^D{2ED~4?)8ObL_u9*e$@u}Vdv-8eS_Z<)n|Z|8t9)5b$I>>sbbOTcFdU%>TXG@Spk9*7`Ij|f*=6=x+_qr'
    '++3|AnGV(0FdhMo;dn#*dlR<F7Lax*VgU*=b9o`8Fm#L+o)el6oC|THSF!ywveE=rX?Lh;z>i%+Yd*YMQ<Pe^%WK3Me(kX1!5RoC'
    'wI7@U`PO@l$`VtroNMUIUDT*C!&@j!JhkLDJWQA+5EBXu1cD+*n}{BU(`izLIS)meI!~Alq4xuTLXAhNvq^Ef39A~jMWo^i{jD7G'
    '`k_13HlFXVnJ^nPTfrQ{dow*?0OgvNLnJGNsRkRfV)MC64V1B#``15W=6H$4lg@d!(j+uS>ch6GfN`tzvWXJQbr`oit_r3p?T|Et'
    'H426ZYfWcWPGzSH+tj3ZvDrEVLbp)`VQ1It9YL3SS5b>0{%9~s0y8zbAPP)v+Zc-{l0jlHYd0KF2v(b@6|@}(6HsW`rlipey~@%d'
    '3eu%DoNCjRB*3V6vTeWO)(I8ZC85_FF=Yr+-CDT!c1UD9c4bMd!MlCQkMHBn*!r49jjLsYNFL`1mycB!RwgZ(D}XIU^C$hQi*GwY'
    '!(`H4g0(HFW~JWjIDuKgMG7Yc>r1pRd6SRZjE;Yw(Iv^{!Epwgga567kajv<V`V(fazZ05wDmBivDR*`fZ7Jd$pqI{<iuip#Z|pM'
    '4=eL=>|d@rNfEuQMPff9&4s62kSJ{!x`lDv32!;wZuB(neEEAySabjPsF=U8DF*-j=I;BX02wjwfBk6i$s024CPtD)lfjLPVhZD`'
    'rt|pZea6tcw=SaIrOjFT>mjl8rw6dLfW6wq{u{5tzWL$xoiFcV7%&VSMfMBR+yz?N$FHh}0foA4(&nyjVqoCiD_3?evwHX8Hf*d3'
    '_x<<Z2VHIFi<=bg8WVh|sG)ljHiITGP9END=S>ktNcsGI=s46Kf~8D*UtI$LcdwyMgaN&_c}Syco5G!bh^i-S<F@g|<}IT3{>@8h'
    'fxwoj58BS$zS{rnYqO7Qmqh=aM}RW^0S#|n>fha#<{O#CgmRkQzNBQu;G^p#77W<${@IIUZ1x-+Q~#Yeuw_zsNh{`=#Ldtj9`rxE'
    't4GW6lVSJ%%WVn<wsog}<swf42PqqT{JPO44dn{oN>sG8^Y97+&UOck{`<+*eaRr1Rf!1d+UDTl9gTRPCZAD>;J){<0SD8$0JR-E'
    '<Ume9oJcho^`DGMz#IZe42kx$|3(yf>+KMohj9mWkgtNcLn2b`5<qtz%8dhI>(_S%54Q(z-3m_=&m<I7G9Gs-cOKwp<{XS&%UhiO'
    'YhU1t-H$g%bZ5SY%D=paDByt)KHLQQA#U=U#uS|U;Ge6oZwm4aqG9L3Hp!byOmUaD@x|_|_YC~Phr!JUgDv0CZ@oJNn_h!7bQ&Mw'
    '(wLhFL{fh@{~L}Aqr88xt<Y+;_ZAx~WbCLLTYxdZL6WL|dKcOQnpI{z${EN^X?9N20-`elOoIcNNBXc2m3=)tprj%kD{)6~U%S%('
    ')s6n;yYMdw$oC)hU%!gkhcKq%eN&$HKfi{tOTT_Uh+QdF)qdA(VerM(q<@(GOPA!_VYnC!l6w2+AOj>t?q1)55%xdx7Ks0N_YfMg'
    'c3;0n0^_y2{d=Fw;6MEjD9-)ucU57=H#Pd&7Fh=sn{Z|+hG7fJUF3Lr7yIvB?|=F=G4bVxI}ZcP2ed*-n?R1faT(Mr)UZ$}zj0a1'
    'OqjH5C|-Yml`O(YxPQC{uN0N^A6!AhHLQ*y;rKwC{I-M)sd@X#?yHY9cx+rn$ba!R+7od6WIouRyn{X;-oZ%jzIAi3eMv1WJNGCR'
    '-_F;s?S2CE`3QLcBdX)fN3j-}ZAmzQ2xchEwznw-j;6?{IloGgij8)znN!E~FxdVW7YO`pSb49RfZV(WQdA7Sybk3J#eu9hhe*(G'
    '{sB>nnD>s!*yKxq(1F?R2bYux@Rl}Qe}K9$G+b!mhW2mD3}D-sY^#42#NAC^AVw_e`&H4rgs|kvX<B;%XJY!iRiBJ`D%_J))OSqA'
    'k-N`$W#S2+G5YipD4VPn3Zs+<bYzHg`GhvWV?TKM_zU926UTn^%qg}6h6bhmNJH62q{&V6-}^PE<H_pAquXG=Ex$QkB8V-Fb$e|n'
    '7G8vp6ahdc1Qz%rFv7i1?zP!==svE$(Kr7rPVxItyMEk74v!sE)x^@f)9RJocI|NtWrw3|)?G4MdNAXu^4h+-(mtzxEQX4Z)2gqG'
    'N&zfwxovx~ZMT+A$Z{{L7b1=Ji^)JH;6Qck;zg%j;p`Tv$3mt3StKw&5_(UVt;tv-<kx!ku=z#z@FcR5`DMjzz^7E;rF|Y==KU`_'
    'U8e<a)Bd+AKuMqlo*YC3d{Y!5TFs8jJ1euS7lx$8C&8xyP^2Dzp$ghF9663NO^scDNfSXKlQyrev=o1Qac~<HfV;$LC}=N#rIKP@'
    'zT?Z263SGw2RRvTz=2aPa(b>c+qw|V2A*;J?bG+)5<jGO9I?coC*oU7w$Z^pr#l@v-Kpe|2~Urha2`qIw1iL>nk28%k1+5!@W)E?'
    '9NO&K&EDb?2f87LIW&}MrbE+|Eig-Q(rbX>5KK88VYgcKH8whQl?_)nkQ}}&1#*ZFKc!j9@ChR2-NY`)(?Xna>UHsh&YbVKMUV50'
    '9uNkGFE@MLh!Y1I9!Lt`2?m;yHQ3J?XAqQA%t#O0gZ5WCJo2hrt2ua^-mtkCpscY?x#d(`8;P}9weZXW01%7zier)a$Z7nvxklz$'
    'BLS^|HN`>OaZ+Kg6&@^xE|49gLAfK`Zbvj%8zEp#m^zLg0y?>fI?#h976CRgU^yLzs)B<?a~%7Q(L0He07$;+#5Mc$b1$4aBaS_P'
    '`XyMi|H}`K|5z>DqbFOY^+rwc+P02mGvZ854eA&LT41}OzJuoF+)9!cltU(4Jg@8;v7J_BY*ge7->@R|4Ar#%tSp@r>MS};XmkGD'
    'rs{GLufGI!IuwA)$iymhO!-`_IJuE*DLVU~y4$8!di9(RW`Y{7C`OMpgJYF}NA;l=o-yn_&dfh?oSE-B&a4`zR9!ofM??BRWbe^u'
    '|B0i|e%I0Gl0tcI)PqMidk;1DPaJCQyACy<q&yRNVoIxBN76POn$VGj?`&l6(dYk(qtAcW(NF4$cBJsaIWIdP^)c$5&?gt>fyLf9'
    'nEWT=U~>OB7{2%QHeD12M|#kX2&}fB&9iSO=XA|RRUEosjLh;yD;{q(I2KLx9xc2I`#o(uPnygKPa4yOCiCrGXfn!$=Dm9nE;M9`'
    '@@yt*drrBM>8!=C(vi*n*N^B}2(wd?(Twx4-04$p;>hMWzr-m2WZ6R?dz>$VBp$CdF|;Q~%2{PM>NCxjTQTBDw(JfC&*9if=B}#O'
    '!a&*I$GgHliwGWMy>>kWvzmJoBrkd1-vQEE4|C))S?&cRkSE&cwr&|_Se~CSnEO@bv#2Kx-g_XVlGp#>CMF8_?5<~*8R9o3lUZz1'
    'PGvN|V$EA<?#9^V)SBm!uDqu(s}$#DmWc$|s*AzheSTL%bv^H%qA4%JCH#BR*6iSe2SBfLB91!YT*8!<!HJVGC5i3as$+9Pkbva$'
    'T<qAP&V<IF2Xk-O`j<9$zQoMr1YYx?&^3nxx3VU83Ev64yW4{g@$iMfv%3d{4>My70}zAOx7=4=vA+v|$_?`(roZW5yNUAWm+#Ms'
    '{uZbBfR`WK!PL28=iW#1<3WZ%iLi!^fLyqSK!5O^brw~5f0~`$%fKvnxc52d^D(*7w-TegP++Tl)c5(NhR$>dUA4)5=w<l7q?r)('
    'xR(a4%03#QA}={n)oM<?8}YtNJ=tQli9zbnF-N;mL@upCYnDa>iIaN|K-l1ta~02N@T5a8SDdAU4tDOnzw<vH$ke}s*D-_V;FsG*'
    '65#&Zw>h&C+4SFeWSYMAKUZ0Eu0X<hxrKw$bC&aLPzrC5b!dX~B;<$pcJAM!{7T-z<@QB9nUk{8*GX7SGfWVEwXcRQIP#`Zh=L<X'
    'A(;%ReBV-ELj#8Fm^CYysGSEFX{`vUR{Pc0D$UlKuhB2Q9K3e-TQ*j0t~TmTyXtEY^uJ%CcG7?E`nQF#4%-p4O;9Wbzq~hGpA7oz'
    'NIl^N3M^uH>@?L2>8ukaTLKE^gy*%*;R<F^*+n%Fle;<%{B>r@Z7kytGQ}L7kOiaj*G^2Z!utHNA0B`97)Gr$bK0tlSq*t#UI$Kv'
    'O-_65G+lpewvW~8@fd}oiY0WE&-0=*E6y8<XWI^1L*p^_BabCGAjPmytTAd%jERPsyw<K(y#{6&)1zSO+U36^NZ8tbAPOeXT^AHf'
    'BW1yUZ^=IAVhD*?X9cEZDaKK$DZ>Ly#WT-8d*b-%=fs5g_ZLn*bL@F>=G3w0PoD_ROT<Z_ij0MkJRKPvvNU`srhj_OObN2g=ZAY$'
    'Wm}D}rsSm&HABan8e=lTDUjR0tNs~~B(sJr=6eTa4tX^=zO*z#>H@y+UQh`$xUa7ibMBmo(OIerviTxRHc}&hot9t2C#^AKCh077'
    '8hGo}v1d;md-1vPCy$+e=4o;I#b=&*>Ny?K6;Y{=gE{~T<=Vn@z5gk$0`L_8>G{8h+rQ7}|FFg5i1h70xMP3FtAB_~KRMwa63Tbq'
    'aNHm1weNS?H~sa|Pv08po4>bXzDC9#-uKGuem~Ckrg=0e4(3?z^QuRedY?c2!JX-cCu7z$a4-k?19-=aNWXZWQ~Xemc=Uw#Ilx!g'
    '__lKBpw8}Uq|r|8<jfxF!|r!rUqUpG^jH7KIjfVCdeApL;FxZCUg=_}Kf3rkc%o~3ertDg>1&QhY=^#+UwNce7C-OThurfWk8~OL'
    '`-|__Ssah27idAFlsg<^-1FHeQ6x(I<aW@30r6E56l~mkk4#<-yzaCdr?PaWxlC(kih9sG2V1a?p(D%F9QZ6AR0_i?oat8*OZb;v'
    'UQK`E!Tr7U&``!idIJRnW+d<}l`0_nPl8HdNLyjo5$K%Eb1<%8Cq5OV#eOVM%n0Ytkj6vMO^A3jSYlkH6AAGI#=OGHiTyw+U1)-6'
    '(jbkA*kfA5(9_~`JTa9(HQeWWnA0x4Uj*$5>VYSf0onIV?mZ9O;C}|>GfyZdA=YXAv#_^P?76u~Z8}m#^*9-n({JARl^_O=p)#tx'
    '-@@PlKikWmw-Kz;&Up}~$lnr3w<hBBEDn`QCjTd7Sbd2*EJxMFY)M3;UA8D9g^qk56gv1iLVOLMS6L@Y7WqB}r$l}nIthk<UWf!@'
    'uneKEMl~i|(U_rJLo%vja14YkDl-IFk4AbJQQ5|Iumt+ysyI#4aC)r)Yfi`Q{6KvU()&F1Arm_4Mv|DO0Ks+|<3BhZ3w%TiAj<Y+'
    'p%D1OZddyd7}`H8C^EdZa9E(TKx4oSu;*5ku@7qd_R}P(jz_!^0TZYX`-VtdxF8N`N)Esm#aAfc6mJcO08==BTdW+Aul@mypuHiV'
    '!EyKz-SHD`l5iB)gHMEo6H>_cK_`+aQsRb4Is`)5-(C!NZfsXcXh~z&opv`KI}Q6R+|D8BsFh)U9s8W^)-h)s*26q-0#8jluy>3l'
    'hO%*R3>AdDuDR8inz1oXq-9JA<&=>xgY)5ufyns?&{I&FSU#c%Au{L?{XZRzv{-1&JpMQ_5}`zQ8N_r8KWpkVFsQLQoc{k2gihVZ'
    '_8K7r2?LBA&hXJ<cAAyQ;Rg6ROkDpkzSfd6k}*QO8lu9G3%%5WqBkcamhgS_6>_8gJL<g=0MqxqmU2JQ!|D;H`KW;bia9IZ`gfT?'
    'x-k$_Gp0<Cr_o`MX%E5UFguH!Jso$zRRN1p+rbkPr>YZ4+12VZ=b&9aPXG+Y*h#5JM=LSQT)c45qeRRoiMqj<12|7TbL{Ek&p%7v'
    'tI9HpLH$}?r^@c8+A=!NSUP+7r)=MprUHC}#!lQ|;1~AaUa)*sls(U=;~kcvnKxkfGs>}<P?a_tkk&G7O5CHx2(YA~&1e*!-L?q7'
    'SB5sUQAulXWH|+t>)GapREYpbo5qX=4TD)^9c6$qXCv!-V23~77?q8eKSUwMu*euSfr^KGS@EnsKH&KU^`Pt~T9jb^IJ@q?;xM7f'
    '6z(#$8RZot&jD)7pSoPW)474?lh&cR*uuo3C1SDA*Ry9kWAsVrZ=BaOB;5RNaSRF>XV5WCn`H#q%;IFsftTqS_;a)*CgJbcm=-yb'
    'm)K>y6dJ5L1|2SRs2rYoxl&AW6(#gk4?4leh<&aq!>#ECNKcX3`xMwhHyB>296-KUWgqi~99mMXTt-DYp?lt@9gXf==;R<?4UE<A'
    'HuUnk;UAfjL(ob<B+a|HAzcVy!tFdIvyXTclAR{3_LxTy1gGj&Lax)!2j>QhClWz)^C}~|*ayC3$wT`_PzXILpQ6N$Z?PKQug*N1'
    'q}y!9)fc+%fF#b*<i7I+ZWwAxo4Mw+k@Ru2;RlOETd-n3Lg+YQqCk>m_8WuW6JjzJrT!Rxrz#)C-W+-W)<ZnR{vM1sYT{zS?~&6G'
    'GnK=Gp_jW*D#}Zzj-SD$A6*bab~WiOX)1T@TB#-}`s6<z<4hUkq-nZnE=)`3QO_7$!a-4+vAwN?hWk~_$SR9!J9~Vp!{cy>KJ7tu'
    'T&&s+OdjkxWCi@Oyb{K%rDn?!@WrjyDg2=MtxN76u-MbrvJ>r=<sDv+@)sN7CuaJG1^vQC`Gf6=Skt2k@M?H8sd<*O9*NmxG8r2('
    'D*P1QJD6TfCTSs+j$|W0m_$I{8m?NA$%96;<8ubm4iH?=b6oH?g7S->i3nKOWW)xayi49`*U=S=?(TnhSNhHEzI%Oe`MPw3(}=J;'
    'YmJKVv<=h$>bs)D*a{uO`YLsMz|hdY^JsAMA_L5RZ|Hf>es3ep3V82MHALs^4f~wCXamQCkaAn)rroY4Ni#SDeX}Mv<LfwpEDrGa'
    '+FcGHVD!ErDs~q(O>wf<1;Kv`P!_h2@X4ywPdF|-uXR|OmO44{x|1MfhP>DQb5Dn~UAOB1)(=jdNLFC=?K+$`7@nnaiT3O#>&<d}'
    'UM3q`Cy!iUSbUxUW_KGiDtT_NTN^K+N0fPN!~N7z#u?-1-XscOwUmHjvE)+QsX<u)jowMTKPB%Y%Iwd&v_d;BO)G2TN{EcB>FS=B'
    'x(1adpFq9o$8oovbIoOA+|X@=Qtxvi+~e3ZYA(ICdB1|ilO=k*`>r}-#XkN#tk}m+9RD$_*F(%9zSVnXgkgbmR+F(TW~r3bOs~W2'
    'hXx&vFvpfW@u{jBuatY9-!?I48Yf1Y*$!@_DR~weGJBv>=u=i3y?WgW5vl_D04csHr?*>+o2?%zQTqv*AzOaptlK5CpsX8&<HCh+'
    'vnZ<WWNR;1^swj@&zH43oTWRQr~7Qf%+#I1Ox;Hh0bnRjBJ*@FH_`Dqke!=E%(u_Z9Z1d{nVS1)7$o_FcIbAN46XF~)xphcG60#8'
    's+;6mn?esza*EE9<B&%%$S`=f)a|x9(-RYz+oF?PY&I7`khIW{)?AsWbUK+iz6(<Nx1RmD%tu%1tlFHuLMO+0V%^Br?Ir8pP-$~y'
    'GLWp3o6KfpKB)rdlM>Lf)pN(`1m3AyXAe_S8gYuB#mO_`Nl?}(d(BC^zSwJsXPcmsR^W}1xW>#;Q_Ta->FhN!cUx-4Nb{9WrOqvx'
    'b<m3j(5_R~ICWU@(eBn2DN)QnW*sS4tHojko-(P&EOIn$*%T`vlS<|uOIRaXz{F(Sh;3Jj#T+z}&G;M1W~h;1=A0vyNvDWOnw(lK'
    'Q_YE~6hbmp%@(H;2KeK4w`*6HkZq=G?s=yQV@E&kbuTGdA%~gXBrYgZxk`zK6X7L}QaJ}H<sjv!8%Ik)XIdty3uYknCm_V+gOqPh'
    'c2uA|;+SL(dkClI$rM}Xt;ut%Rt`!Avht`lIP<NdpvinWm!F~Rc{+~{X5ONNLRB32QpRejNuR>H8=V!qUSAI+7EY#e&WcVyRG7@?'
    '3Q$=lyfM>qHky<a(j>4#VKSR5&KQ}hG&V8wIVGbEq}~Z7|Dn7;lbKvGI|=>DoI>lW8JW2V3Rzh|Pi7L)6Uf6<aIz|4l9781K2&Py'
    'VD6zpuzSSJkxJIK3mGfL3EMF(syLF%=4-ih#@1PTIHi<Itjc3nPXUOsRSl7u^1D_p6oTo@D1*4ckvYVf8a<K?CF+yYn2$uBT`o>d'
    '6~k$Ge5u>ly~ORxJKXtEJWJ^GTEu+U8!8KtFW*%zGnL8beN*jE*2V=kFriT(QC2l?mpLu9y$CZa1N=;bFt!o085i(FZr0QM%b7vH'
    '%UT`akxuDGl1RyZ5h<k<(lUfKoI}Fx{)Ahu_!#EH1*zf`D`gT*xwKz2<v>X9CEuWtG|IPPrtB0b8*o5KPNw#1q?p4-5E8pw0jh*X'
    '@<o3m`64wE5|Y68lhq0gAp;ax^G&SVfMpq)8b<;@Qm~7)$)cW<X+C&bSF-Hv;j@Ql^gP*Rn3W#P$}8jKfH6Iup22GtsTs;Vnwn`7'
    ';ihJkzzTCcr3*z)VD>j=#A(6yf|9lebETzZcD_orW;-Z6VKS{F)k-lpl@%y2MSdzky^<fMa`{ZQmdSbJBd6*E3{R#jO;0|?W6VD`'
    '!>dOYDN2qrp9+mL4+TxypR5#}se%b2(k6*%5VOTe+sa8Y#i>cthp7Tc_9;uQ3rNRSz6hdkGDq1o$59?|nrWEFl<gGKDnDDtzi0(l'
    'D9Jhg9DlS@6%6jlY3|9UygZGgvf6P9yCO_gs#+-*5+u#!Vw>kCYOsE+kB`@SASWudVgaPp_&78IIDBj-ED+Q%%JpVtSz<n&%;Gww'
    'Q`My=;Yo_cWY$>`xR#4#8s7TnBv*J$(0_UQZ=do2M1jcXfC;mc*<!YU;vm3-qq%tMJJtuph{;K)pD*U}R6idOBzxDN!umB-m?n|`'
    'ru+@03!_`ePCh0wd2S&uQhwl5P?wX!!JI}2nsJ&R_yhAHlBpv6dt@q|&%;=<u*~wCWGYYZbNO7hk}b}7N)hR3b^}%+B8+mgEHcRg'
    'I<j{h;L>sQ6L%Xm+$1=PzN8Sd_~D=&j{;4m%WJkQfP0d%BO>#&g2Ysq%oaT&<nsJrC39FIlzdO3$0SJp0Ms8Tpz;41JzfKr?_-*<'
    '<`m008{pQfdb<hxVJAMG&Vk%aXsj?IXdtBRvasecg(@3$(~4i6ij%HTeosKrcrurPifYu;$th=LBU#I+!d2T&Ph}-@1BHnK&|xkE'
    'w48qo%4JnKd#XHDE*S0Pv(zm2kt$HDIaRuxxASF3wwi&~kh`+L&#<~uhH^ZOFm&pvf>xQR#bh4a>)Q3@bw5!hvzehp^}j4TYjiEV'
    'BcSLykbJZXHJ(GUED@L`{CUZcTd=!y+MV&XQ|(op>i9}iN;-T@tg~SBU?TMkM^x^W%XLR4+|<gjxuZapm}Fj1_pH`35xS={SuK`}'
    '5xVDw?9139<)!2&@%ytLCX4lOi%CK;54JyXXf{9N+i9F_ur+<%FUn0&ooX#z_4W(tRP<iKRE;^)sl29ZRh_Qw);sIQM5F2f8mQfh'
    '&@ycdSl5NN;q`RJ2MTN?Vb7<qmiMq$&6g|1;2whXn}CLja|Ydt&bh^Pxn5xsZf}<j)Zc=AXjleC&{TXJh|R)(f}#VLOP^AX`>)B!'
    '{TFEnhDcR8PlqL-u7Er-chW$Tiz*Fo4dX1Gv+EHmC$MqW$>AaayPK-WXJNr8RLXWS=i8Sv2)O+ZS{%kTN?1R^8@!R}n~}CBt2L(@'
    ')csS2_QGoaWb`(vQm7URIZrK&!UM8NWluZ|9ol0domw#fv35Wqm1)vFl@fm{g;VOFnZjdx5CPz2%C4CMPM=!^JrOlT<i?D&3QQI%'
    'XkuVRoL^RIwQ|`?7qEOrtEQ;W*+nathu6pqIrXxVHWuZ@y1TLh^OYU8FbliR7ia_0R90N?HrJbIgXpfovRa5_1l;zIqn3XFk!m71'
    'ELo4NE;WNxm9JJb0cG_j#n1COPZ#bec}yY)HzBI_xSX>rTard3&;C~$`+ude|IeSsekpCS$<Wu<hJtC&`pTFWrpQ`0oZ{TW(};Fy'
    'SI@>tE7DFS=W4i}N)`wjy*#qv2@RXEh~s1<g<?KEITbaA$!fk@i)h`i(pgeH3Sq_`iWjM3MADW|*l^g9fWYD0-P1?1DFAS4hO>f$'
    '5>~8DIW;YVDvndAmX!?hXZ;=@Z#O$m=p~7#;7bxxX7=&%anOF2Gv+%ft}K!zrbwDRutd_<>uk21Er#WjqB_k_RuXL=vrFlbjFrwK'
    'V;LY@Z0c|l{tm-aX5>;2a$e3jWDvk$8j|3V04mj>Xj{2+t5!N$Xw!bwr*voXQCZ!G$RtZL;}N^1XlQ=`?@vzs<HfYRttok)Y9!gT'
    'tt+Z$d3X`pjE~5BuReJznb)NbRzy;P00yq^#uY3Hep+lhPDB1)bLy};kPlT1P1x3@?6riIY__`4ZaoYm^Gg(H5m3{F;g+bkLV_@='
    '8X<p`X=W;w3Lg^~Y6`_XIx6$rV_2oxqqG3b4ldmvy!kdJGaB6A#>7oS4_vwY(WUh4F?oU<NM!Gw+8&*NQXDGjXqf{z(Zo?0EsSul'
    '0Fk6C!?CtnR6xF*)sdQfp_ZO*+p84)z3ucm<Tuo^TZp|L`f{=wFA(|FcC$qer25tdIuj9YkZlC1lS$Ki2&e(w_TmZ8DWGCE&e@&P'
    'FsB**9D`}4A4xv%hV4R1y<wg%<ui0=hZ|ii$&ZT;yEmMNrZQD%#;wH<Ehan<4H@HRd9Ac4yFNj(>{%tsQWpL{v`&5%P!N4Yo<d^5'
    't1Iw1cEp~t3)KoV9{QTh72rE<@Ft_ar{QaPvRbig>>IS0thx32X{4zV6rSPdQ!wcS2M$|<qOsb9`G}vl)~r=)$s#f)^!gg3*U((q'
    'f&KoAc6TYBfG26P)RnOhy2}3I@h36~**iOwpbIl~G?mR;>2$%$P2&G>a89*cW$=L(;*8LFXmSBBbIi{dp?oH@V9n>UDXTaIKMFZ`'
    'mCr3KFq|5GKvp`%O*&P?2!9z%XRNjHNh_0uhRn|<Sm{Z?3}9!nn6fej1gxB?Oxd<-rBFy&Irui2f$zC2d@q#CQ+A4*p(6P_G%=aC'
    'rl4phk5gk8D#b$C8yopamr^tC(e&gDdPp12Z|6(y(ZZbjL?%0)%fqHNmmiP2<Ansgu+~bMY<?{6K9);7k)4_ePEPDdF*RAq+c9&#'
    '&yVK;C4i4fo^FjMzyu(Ya6g$UrVBZZsPQTIn$E-ctX#@+AIr?aD0Agp(T+_+A5-OWG3%jC4XE8*g(1PeM>F`Ze^ecNv2?yPo6d~E'
    'rzf(hF(QwS+lYg@0o3?}B$vb!@myvc%cOG&IY3N9x$LMRP8BD!`5F!pCGShb#+d*`N{4g;>pTE;{wQ<$`LR+iu@0<zzEmou5{pTU'
    'h<2t4*Z}zA=M#w;^7!Yb&G#E7B!LciA~RWUBE6Y>A~!_?P8VVBxGnZEM6V@SoYu|hn~xoFs>SqFC5FUVsAi_J_-m?AF5q3X*pbR)'
    'u~M0eEzAP}EJ$C)AS<d7jTfx7#EdtRvEVcC!dQCB&zwSRAOZj?)-*`Kl#o+uX*-QL=l4(6d+ky>GowgpEN|s3W@0FavEh6rQ|jJ='
    'k6t7LfVd5DK-_&IJ(W#7MsjMcluIMgKaox2o1BFTS}8LINQmHosa&xFc=K@p(0_(%J(2ZKT?0U99L>)(5CC}xrqp;si>`^h5*_ra'
    '((J_T#1q&Oj9F8#dgc8yPngJ7ia2Xd%}$rIJb&d32ppWh>;lu2mRST|aw_BffSMq8@@bFL^xCF=$ki=L$^+;!-4|gcb=uvvc+9hu'
    'LC?K*JsumAOIf%1wB5DQdowW>OT?uArnjWdsB4KWr`bZXgr4VPfBW?IyMO!ioj-qb@$J8T`q>|$QH<sTe`JI){R@6@Jhno234Xui'
    '_~L|_(UD+3fuVmw+0QY%8Prt4x$r`fghjglci34{#Xt+*JWN96V|9#x^=z-}h*x?m;#sHMYj;tPI0PT7&iK>M#9#qT7OhM=IYoEz'
    'aER}IhC_rB6nY5$o~DR%6mJZkWE?;>z`Pn@FbWw0aB@E(#Vm~C<qnN12F(O>v?2J*&GCOf6|)NYB#7u@GVg(ZTY`Vmap7NzD<=Os'
    '=ye)9)?4hs#1>4zec{LqwAV+55`%*O_xqpzUmyPF|NP&6_kTRRieSC6H2&1{F>9&_%ZeYPU&B`l4@RJ23@}73Y>hA;BmBaPV|agA'
    'WYV23L*|PQhP|C>!ZbTJ-TeR>Zy@GWm?{<a3!`2^(ZBra`%c|`MF5Wg&DekaW3z+sIi2y7|7(mU+{$`$PGtSHLDm>54DmpLz2L`-'
    '&2|^?#u$8|(rqH7=@jAcv_YFjbg@xUz-TZ?2UVK-a7Zu}`_QPSP|o85ykShVzy7N2HgRCB?)Z~H4_Ty#Jp3aseyXU8z|@@*!-&R<'
    'IQr7Y*D-I@bjkwtzFnOr-&?EGLigh7`Gt*yCj`D%`dMjq$lar#B`jdv()Z#q+|kCoN+5Qdiw!zbC`o@_j`L!CxNt#!S#`?GZa4IO'
    '#uxCbG@gbnZKs1RlK=3zrdwfGV%;k{)s@`RZ0y*RPXUL|yNCy^-@=|T&WGm~#hJHi4XeY;M$Fhql!xvi$|`bE+2`*}jlny8d#psQ'
    '!W$J<x7L{9j+1~Vr%{cU6Eo5$xXj|$yRzff@!}QlY>Ywf>Bs#&iU3<*jwR+Ig1+*XU|+CxIO$f*T~xDPElE7jnE1y14tz_%e@Pp5'
    '!8%d_&Jl0<aqik^f>*QRzYw55o858EQlJ4`?}oIAiqj$fW^BITCBK95R%nYpmn6amH4m?n%SO%~P6Uc25e2OK$S<JcIrhpNZuri$'
    'VQ<=rdm(kZ_@XpRe`L)dN^z(S7@<b(OmOfsdWOw<Afn|h9#l_}qwq~Ek??-{Xbyk-rqW)c>K6Kg6M}U&3Tx36lvt;(V}l!42AhAR'
    'OEItArC9AZ#o*GG7<~Aq&Z&I+DkgQ^r1Yg;DDuILuQ9l{?;Z_L&4!-mUTI{kC%(SK)ZUxvQB<cA{sX^JDJdljlQ@i?3bw=-0$@~J'
    'r&Q`8qSy(+&j1v%n5ln5H31yB{|5XV<h6mfr6O8c-&Zp;Cep>=le@IeZ_0Eq6iVGd=LYpUB<N6(0$1D$D1l1=p%Qi-YuO_U^XA@A'
    'LDy9G_54zcU-L#cbWyK_5a9wczr1kaLX0xbUe{zY@~)l=gD3Bw3<Zm>oUl5q$|ljhsNJl0_@a}3%`O4@_LF`OI`Xk@x9x%`$57Zh'
    '8zL;D7~;ME#zV}v&J)5t@%0tSzCUQ!OECjvx(N*pIxDTNzN8`yOvutv_&OMh_@0XgMk4Aumao7J-xBvjt`WiXXyBsLM$6MM1gfhx'
    '-Zexz34WUHi*!g_{-EQuPvT3w#UzCdJ)e@o*4*PUTqR>kj(zjaf2Vv1{oj5*c=JmCv%7LOVisNF)Y$c;y_TwT5pqAKhYpK-pnORF'
    'd-5u(`3o21QkXDfl=%d#@R5Rg=Ue3Xx{?U3Z2YVm!MDk(OZHOZ_8wjc^~Jg1b*dD+9BR&rZ&Kpx#68p4;)V{!6dLNGl7t7BFzg|E'
    'A%sOxFMuZQ{Hth*|IC<hE6me^;3JPXm)6%<{VR1z{qVI`S?V>GJEi#reREUJD;^efZGB_4<glD}lK47_d+Y?)O}2WSCHX$F5pD)Y'
    '>2WqiHrgLrWbsib_C>rKs_}RL`NaqE3n%=NjAHb8NRCd1tCWj8m+N1>E||k8dAPB_b894dHiL_hf1dq<CF)A7z6{HdSnG5ZR%3R>'
    'U2)F9n+*?Do{(-=N@n{ZsboeD6LKjfkuCc7H+SE9B(pO4qzPrGfA5w*O_RRz8!_|73Lnzp_BkIW)={hvF5lX{a>u-a9qO0Vn|Q+a'
    'I?&GtH`O}TzkO-&5OcMtsW&^s+-8_t=EJK>d!t+6RHgqpOzzEVgWDGs#_-dn&HitKnAxD);p@ZXMah#FAtaf=V8WZ5x3F6T;Kugu'
    't9QlDSMd5esXZTFB9$|s_Amf74vf7Xl#N6LY+1Bop!G<I{VI#19ADUiG6=<UN(A+~<el__d>QwxGqN#^LeppfVLMeH)2fybs0x>e'
    '8wTEkFV|8s>vrXjIE=<xuPnLsDk_tP5Z{o>y|HojG<rbxgDd?TkMPLw=0#55LkXp%+Ii!_;PQ=;D!*EYU)v_WkqXN%Zi&IQ&Hg7_'
    'es&w&-rW7*=UyuAh<$)t1zC(3HdLg!*xx?=kB>C#U>`)%)AGG~fpTf^$-9R3RW|hpY&xFMH>&|DYSCVoKf;TBn4XR44J_#1axWJ$'
    'A|C_qSVr!cX_0Ch+Zc>}1e+aq<rG~3mfC7NDdRCUdmT@vp~6{%bxV=B1!Up?jK-~Q6i@OJv=baIEHCZQxg-YF@05<U+xA)#L$k-7'
    'B-if@)8?rL*^ADXX3x*37Lw!=NXNU0<WHM!BaY#{q*}<ODeOL#2ach5_6b0~p$v!nnbCtInpT>oCx1tdPoha_NksQfk}HA+*l6O7'
    'wR&^asmA7Fk%A{;za=o^{LObwYTx-{laAgcfo~g0w_?-6+&dFXAq${n{q3JUQSYPg?NHPSZ`5jUI&{!Jvy9&o#XPXD{TVPYj8g)P'
    '8iBbDQT!iMwgX0Vf)K1`Y%UhA>|t~ZQz{1VrUk=v%<B!-WDqfkufesq22f^S%7{W4s>R--S&mpKwfHa=OSv*Bf<QH>|K6_=;=w0!'
    '!oIoq8LvRR{`rs|s7`r7Nj60pO$-UV2jOvl#$x6(5Mfv~jORmqMI_Jrc{VuBcy>}LpQ=DhCAR+JQCJrhY?8ZOrv=P0nUK06ViAo@'
    '<n|G;GGQBI7z8X&lmM%c7YV8q!_2Gfaza_{?p+*wa+MOTQo71VJ72=!9&Y#FyH2Xtr7QhU?~1|w-yzNIZr<zv>7I$WEh874FIyWq'
    'e+Y8=)hT&ZrrB8&1bI?&`y$Yb1ViQ$q#zYCqph#)6^b2jv~zAzprgr?&GYaQFZg69QzBhRVa_>R24D$3MpqY3p{_uw{Te!NuGC4-'
    '9>zJr=2~`lN#N-tygO1XS8_!xi;$cwh)n)Ot{~D`QOH6MBAuBOnF6}4i+n~Da$+(grV3)JD2njENl}281(BZ;Qz?<lV3|x_<feXn'
    '6228PC(@aeC{BrVE)Pu<q1iP2H!0F-_zNwiQ_x8+_2ZLi>f=N@pBL~o2Yo`NY*u8`@NIHR<gzEyg}lf>^J(~)5*cbyWU<jnk<CL<'
    '_#b=#P_h8*WE#K*@Zb+XHi_e!5=D5*!BY_$%HT*csY!vOEli1g4tvUpeBneI%H^R8K*A(+1{i>GXHo!e25|x%BeYWhVG4$kM{NA~'
    'WCkjw(^Dt1X@DqI0B~R+nH<1Wz#)nZAS9ig`tjMr6EM#(ql#2?Vmh~R&h0t|5$R-eF~tL&sBk94NTpJq^pu~IT-y8tQ1*4qd1|By'
    'Cc>i~6(v#ZU%kpQ;1GyAAITdkxYx+`rT&$RN+iCsIk<=Fu$IB{_(p9s<MViF$-;OZ7Ux%4vn&kZvS7KsNGW(yCbuwBKDe;rV%V}c'
    'Z#_&!3N4q!XR(A8i&<FLis1`7@h};`)3Uuhf(VMJ#m3yR7~vK_&c??0G$!t1-4RwdEjffyMX41mzUJKpl3IsQYK1f#w=w*@1`S$n'
    '!#J3U!DEcx`3`V2sEBH}A<xtC7Kl7J0}$qm3uBlT!~2ew0q=7<#orN&AXk8h)E30$Ao&u-M<g8rl6AizWB>9eKmbmt`Yq>GJ>u-r'
    'l<?Z8FoeW8n@V8YxJQTq5$%5TKE?Wa>r1Rjdth%3{Os=TJ9l^AdJwb7d<+`zDF<W0STX5HsZ~0?)}T30@_-~mX;kpH5D%R$1wId1'
    'tvm-l9Wy7eYLP*2mi|PpUY=nIH1Suw`g|QF9`E#4EP93ej^4_cY>AX1)yb31CW5A#wb)lGV!_)lf_Vk<<^DxiV4dGqB4-?dF=UdK'
    'R(L14iKou`n<u4wb%Vi|K>GB5eT9;*DxpKvB#}$Yd2Gx#lVh>|Z{HwyQct0~cO8cr8}raQ7TdXZJ*Fs`sO_7J52e#7?Ej3YR-~-Z'
    'ZpEP1pbX>lZ7s0&<aasG^M0|1+p8XE2qgZjN)PsUE3jj-v1#-M#=r(tXraU%8coUDi$mpy{O(KqNWqMT){suXvIdp)%}xY^bCfOa'
    'Nr?=qX!h!y=j7_05=V@lk6}`849vG?rn{R1fqI;i^8o|0&=`xM=K$wNvDh(#>)WU!D(40GW#*d0u;$dV1QHsSs8ubcRZFr2?zh<C'
    'WG;qz>YzbPlos?bnS;epe(p*qh%Tn&j;T3Q?PoNk&ox(7Ymx3k-(0+b;KK4DNns2?@Xx)KTcC*8oHtY9(pXM^)<b70=$<3dTJ<Kz'
    'yt0rA7qmS{%9-ZsaDs8qDZ3dI^Q}9`{L)Hic(>A#ZKYXtq>rnHL!x29n)gAZTwRSwfy0ThrLCJ-EOdNKHyPMQfe@h2rlLQ-guv!E'
    'W9Te0O9q$nhLX^v&0hTS?*k_u%F*u3JSu}7_ZW9F5@wWA@ZF-EQT@wb_P^j=9&7+fQsI%g54p+`9biWE(=?59D1x<g_Lg~B%M*AT'
    'zKF@JbNSXlwuqJFT4;4V#9GTG-l%!YTZG1UAkin)6t6)ZItY|#iQ#L`sD^09N<-z(!3E3TNr1$>=)g3dmtTHasO$h3yBFR1zLhA6'
    '6ORCR?BO;SJH7P3zt>o7|Mjj|?)~+qTmS2w*t9~p5hMT5|MTe8<ihtRK$%W}if3sB?@-J@DC${_lBzxy>P*DL-5p8*7GjYqO2fvT'
    '4gDM1MWZSqFL|skHPsc5urg2X3!X0TYlyGV8Jj3`KhAA;?angSR=ae`8?+sP!n{b%{_WHEexa_e^xt?uN|XBLDMF2=f72%0nvEGc'
    'H4GQ`ECF={wGi@)!VAX%HEH>1ZZ3N7F&(u=8%`ZT-xA#UB)sXw!IMWE{s5pDU-(AeK8zWKF+nbG&zRlE#%Ayy3T(Ngtrx|qr}L6p'
    'C4JO=yEw_q-hyUZKb4*-%d<bda3Q`7^?&;K<FfIDa&~Twl*uh0#?V*t7gxNEDk#1;2e$#u@c#Y(5a=27)|d43i(d&mce;KvwlM$G'
    '1%*nRW`btZ*c&A_^j7AO`JK)>V2o<7VSe+gyZ3)5g*zQ#y>|-_Bk-7spu@ET1b+WlH%wm&L<=Ewou|ZaCPjXn!P)b7M5Fg_(NI{<'
    'APHh=*vgUx08bZbjbZZh4jZUR-!2-jX(`)8r`zrkw=n1M4K6SG2ePX1FmzwhYU6=M#b8ir1Vfu86l%jZCukDW8w&%9AiDs%vU4$>'
    '<ee`b$q6QF#^$fd{p+juaqlAy=Ka^U`ZpeteQ)#T?&~*9+wU?PQw-b32M?eHIzb{+3K`Os!?S50ody(NLLC4LY`rQg8FqR<A^1;v'
    '<sdyQ28Kur+x+svjNw3qNKqICUPebMh8~6VwA9fO21#XUg^!@BXw-dhbFg){fAf|HCnv9%PbQPReu9pLn`dC?GBC6~pIJz<vVs9?'
    '?Y0vy!>feng3v0>YJzORCrf##;R66D1zG|nj}j%)oPGHY9uFc|((-=eYqW^NQ~x&)j2Yee;tu@s9iq!ae7ZcMP>~;o3T7~mZBRYq'
    '=|;Dw-K|ZZmbR`0-3;n$KD8#Xq3tS?0hwsjnG5Y`J#lsKV`>yf9<X-srI&zaL^Pk9Q$0>g8H*G$WLzv<=i*!uz1XFa0qQD_c`Sw('
    '8)QQXlbBINUB+XO&=G`hfU1YsH*fw~pC>V{riW>{>uN#a6Gs!7Qu$?YeH6VBVGfc@hXw|#W#(c`7n=R~<W^!p9;7K=mZ!Q1IC>}0'
    '=y^WWQTE1&_}O?bbjhtcpfHl9=D@MGd2(0nj_14}tv<v3y=Dx3T`F5X7x-iKx^_#{JV?*LtoTPI`%`E%yGO&CRQ?Z@O5^E-o*fxE'
    'Tdw!}iiu5(z2Ea5>3dFf=GOH^+m08vdYZm%Oq0`^FI=@3p?YKE{{?N2_K5'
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
