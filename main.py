#!/usr/bin/env python3
"""The World in One Day -- Sunday 29 November 2026.

Draws a 1024x1024 newspaper front page summing up 29 November 2026's
world news: 40 verified stories, 13 illustrated highlights, a world map
with a numbered pin for every story, the day in UTC, stat boxes, a region
bar, a date check and a sourcing footer.

Python 3.13, standard library only (os, struct, sys, zlib, math, base64).
Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
Deterministic: no timestamps, no randomness, no network. The two grader
runs must write identical bytes, so every value here is fixed.

Type is set from glyphs baked at build time into 4-bit grayscale
coverage bitmaps (Playfair Display Bold for headlines, Liberation Serif
for body text, Liberation Sans Bold for labels). The bitmaps are stored
below as one zlib-compressed, base85-encoded blob; the decoder rebuilds
them at run time. Playfair at 48 px is downscaled by exact integer
factors (2x, 3x) for the 24 px and 16 px headline sizes.
"""
import base64
import math
import os
import struct
import sys
import zlib

W = H = 1024

PAPER = (253, 252, 248)
INK = (20, 20, 20)
SOFT = (68, 68, 68)
FAINT = (120, 118, 110)
GOLD = (185, 151, 91)
NAVY = (28, 43, 74)
RED = (158, 59, 44)
SEA = (216, 231, 240)
LAND = (233, 220, 195)
LAND_EDGE = (198, 182, 143)
WHITE = (255, 255, 255)
GREYLINE = (180, 178, 170)

REGION_COLORS = {
    "Europe": (158, 59, 44),
    "Middle East": (185, 151, 91),
    "Americas": (47, 74, 110),
    "East Asia": (126, 42, 58),
    "South Asia": (196, 106, 30),
    "Africa": (62, 122, 62),
    "SE Asia": (46, 122, 122),
    "Oceania": (106, 74, 138),
}

GLYPH_B85 = ""
GLYPH_B85 += "c-ri}2YeJ&_cwlKXM0JOBGMU(f(T(DDg*@93L<3{5d|TOg(_qLA@r<(0`f>!DIzLaL@bnKsVX2@6"
GLYPH_B85 += "ciQNpn^3d5Tuh;N=V)LpL3_i=Xrj=_xJuk|F`|$$!2!$+&j0Nd+s^kbMBqHefmGy*=qDXct<x6bm"
GLYPH_B85 += "Q)UnP3((o3!Ni0Xtj*Xosm>7l6D1U7)$>(*hQ;N*7fmp40*l7l{EiV0%KWQ3G5-C-IsZ8V4~ktOT"
GLYPH_B85 += "4MvzTzp0X~X_l_^oHupVMm4!GQ46h)6*S$y0jR>)C1@IPBDmI58|-yq60wo-kZN{zp#Q-*j-sw}H"
GLYPH_B85 += "lTny5;{gcIbyeie0J2r%lY^laGl!k^`Wu<Icjd{6hy~P_+W!VuEk#tFNgUq7n1#?)XBi8t!N@65k"
GLYPH_B85 += "Z>0xJqUg6>QKFK>YGd51(fE3-LW>e3+`U*Ut2m>vz=bat9zOhCVc~D9s6=jrD4ub155>>BrNXJ?U"
GLYPH_B85 += "gGx>N&M^{HIb9)Q$(#-0y$K1C6FOr(E{n>Rej)!K3TCA$fn|yKrG==1BQ6HR;Zm(Tn=O(11aE#de"
GLYPH_B85 += "83!Iq>bCy(fO13TiTLxOh-k>q+7|EnpU_wEz-7qy@6Dr`14jv0MwZz=za8vY61vB=pZzX@LynOEr"
GLYPH_B85 += "*>v{C{_`j*KH&9E4S@W!G<0J!^LA+~v1)0W&3_UNr|efRB3{BFgV@Y2&@81@su9t<>2uq+z=0Oyf"
GLYPH_B85 += "rMW>|>pR}Z$`p~a16gH!%QsIXD8{m-n8IP13*gM+5D#QL&naEOR!lo&QvCJV>YNNAEH|PL%vi??&"
GLYPH_B85 += "Z1FF>U{J=H#_T#_pby2>q5IFF+9_kT^31Ol$`-HaLh0glE%06^Q75y`IEfSF!%(IZDqt$Z;#J9HE"
GLYPH_B85 += "kn*wi+A2Y`EWxC4Z4AZPbh;jhWC4lM`d|dT27o?E#>-Z>k96ESW2U?g~0uJ`F9+IzZYKqbgGp2rX"
GLYPH_B85 += "n$c%yG-wn)!+x2(ey>pJU-pGQAD4YC*@@*tInR<3hQae7ss84K~(dH5yW=^R;Nk|GH=kb-6Bj5Q#"
GLYPH_B85 += "J`8e@X`=p+)9S~Tk=U9^*O(?#cF*XW`hB%S}G=-N-mYG>~HTiNm2RqIr{=ElD@EW38QowdngV46a"
GLYPH_B85 += "U&Z((I)Lta2wCH9DuO=@6n$~!v;V+5cNvs382VffYeItPjl@=EMewYpv!>r>Mw5(I7%`)V7Sq@+~"
GLYPH_B85 += "RcT!g8DU-7=XC`;b+QZI)J2%}PjszCCMDviEWIeAmoCCotczHyi%8N%*b_>`Crh@7N<_twF}Vrd6"
GLYPH_B85 += "C?Fm<?74$Qy0<6t*g~3U4%`5T2$wQx^~Rf^LSJj@vSbRxh}$7t@RKT6=3&B;*85ra1X*n>YIiF7u"
GLYPH_B85 += "5F+DaUhNuxsX^pisLeyGqN*QK^+?s;t#Z+V$79I!U{prMn)kT;Gc|Qmzl`+J9QRHeA!L&ARJm%Jr"
GLYPH_B85 += "x^cgB?K!a`Bh(s1*1>211e!*yL*$92~q>#kSpuItq9oB#SX(ohw!NZW{#qz^12?bo~|7ncO%Ti^X"
GLYPH_B85 += "g+OH)GwZA+?Qh&RcU@m1?to@Jh2R$15Lso!`uQSCOP;#e+##9iRca6kiiK+uJI8ZGg9M?$FsMWMw"
GLYPH_B85 += "lSGFiMy_Jzbb9bAiohG1O4*JG;F=y4XVp?hh?xF_f2+9urW^mJ^8S;cq7k`o_iWs_X?LDdQ0wPKv"
GLYPH_B85 += "HBjJPK@Dz(5dSzyzHdua>8m(6(*zjzk({EMju1~?9l}=gOEPxRN*}f8dT)Lf~XvWvP@$^Ly<&0?)"
GLYPH_B85 += "SEsb6<FkhG9#=;3kk-c!CNlB)EDaL}GG^swwA#HXaEHM|2vJ#K(==%q9(2O-3ZMr2o4lV3r0RN`i"
GLYPH_B85 += "_Z(vk7MRV)7E1e$2(B)O2Gj<R&p^V~yl5Ag;Xpal|d1Z0ko`Jj`&94Ytzl>>5nSu44I&>Ne<+V&a"
GLYPH_B85 += "a_JaB`QC!Ya6)==lsoGu$d&>XU3fzza0Tw8e0zMW%Nyt46^QhmN3S3kf(;QxW_bVyav!vk-dEz-i"
GLYPH_B85 += "8_u07-8y#Y9oBQtX1x;OkLp7%uRipFUfo#2`cQwjF2sGWS4>WyKD1h|w9FBGXqiU~y)aibpfGeoR"
GLYPH_B85 += "HYE5yjxUE0}635#iU`mq$tJ+3nB9M>PpX-tq3WUqJR|^vdGktTNIP*IXRRf88u4VMZNKiNl)uSDP"
GLYPH_B85 += "oOV3t3nXsFaUUL)2dBjn)a*A0{ghR+G=NM4qD4<*Grc*DSS^|GxsH|EET9x(IWDF5(}$2)iD_{-%"
GLYPH_B85 += "rQq>HfVAS@TxLD*P=8-P5IeRHc|@S|y2sC9u2JL)10wv#&VoOr-Z9i<_c4CW{^RO>u&-!a(3m8mW"
GLYPH_B85 += "?F#Ig}g8quDI^Vijy7i}K<-5Acw+5-5-`^_Va;dJs_mx`~Wr%Pmm0OCB4b2$k7Uaor$Kg|NrOQw&"
GLYPH_B85 += "1=L$EnIem|TUObu|3SNDh%+J@quMPTZ!|P*0o^U;w<5=!b}NYu+3}#eWn))6^|yHD-znDLV*X1@s"
GLYPH_B85 += "Mf6v>=Ku!)~)8)CH<k+Ejy0qH)`J^uja|xw@~J;jQs6ZmUz+kw_D96C@bAE{3%)471}NSiUg>xO0"
GLYPH_B85 += "EM+Y`vjaOw3G1X5a=g`YLXW6B5i$DO6yZ#4d(O;_FNrC_a`!OikyhOm~KAbtSGiqnH41p;-b4Sfw"
GLYPH_B85 += "2bzdKnpiY(blBSm8yEA`O~-Rh$GxFklEXsaxo<Y;P-R~HSvm_$^g5wBP1qmjy|_0dMApS5TkleTI"
GLYPH_B85 += "!njlCFEgCthS|1HW3|%xw#Lz_(F?7-7FY)W5i5MMp(MXIceKZmyp^rvlT+>HerN(zs9a}7#S1pBJ"
GLYPH_B85 += "EIM1Y(sD?j4}xW6p0#Lc0M$9UO7)u=_Z@U|{YrPpLCHU9EUJ_ebd)q47n2+$ii^@v#8{@8((@+P2"
GLYPH_B85 += "@cglV~$6YW_2+WOXsL0t(vY`Qb;wA-dEX4Ea&11x@3JAP1hM|b}`XV6x}-a;WfR-5_6lQ6N*?+h2"
GLYPH_B85 += "HW)4#?Gc5z)%2)cY+l`W^k#gT!*Z>k=)O38JXC7O&~OmpA}TdYuvzBYFoWS)MViFf>yItgWCmBqG"
GLYPH_B85 += "Zz*<E&(3OK12UCD9`DpVnw%RNCgVHdpQTtxd=>N&-knZkmc4+45T@Lgfy@2dnE4~&9(bH(i%9<Yh"
GLYPH_B85 += "$G(2FZYH29sw5Bde4C?@iSB)5iBT<P!C8%k|7D!(ug40KI(mlaE?n*=!_J9)Mpqj`LTpVejMC1_x"
GLYPH_B85 += "<cMr)t`uR+zu=ap12%3va%sL?=)(I`h5tF2L+?dFg`)a6xJUl)IQ_rlR34{~!W<f>%>}Ml8K)me&"
GLYPH_B85 += "r8#Pa96C_rw8vAvC0iPt2|q(y~2e_5@b+<Hc2NdL6h{5Zm@=QK~5?`7pu2V_}b5!YUgaLU2c+C%L"
GLYPH_B85 += "2@iXd(w2i=Tt)4z2rS{Gd9JN=r)<uh$w^H(#D#YnWvveEOhE=5W=ds@4Y$GCtO3NCWy{o-|sNV3x"
GLYPH_B85 += "#HO0c)iH!E|BE+|h!D?zIS-jq%;O6ps+w+NIE<p#r8d~VuJExF<N<hV^A`bbVg`^!^XJ#-94Ad3("
GLYPH_B85 += "`8NMAJg<g`O7^}huWVVSIWv;hXLbf~}dWY@GK>8KMqBH_+c(Y7#V`s}4&fvj1eXsJd_@jI|P!!L*"
GLYPH_B85 += "6=oM}eCnmRO}ZS3muIER+wrnWVrFw(6y=^U<l&_(8b)ZBjYZYIMle%l66857@#-!WF)a-$(x`H`D"
GLYPH_B85 += "p~dvt0F7rQKl*9RH$=7u~RZ2t8~iJE-N9#q@Ja<4cudpiQLKD8vB$P0~}Z<&gO|f-CL)TSW~C&UH"
GLYPH_B85 += "Rh4oJtj1o8!gV1!@R#3bOrLC?%RDXd!2Go(9Rm7G0_fnWIZ|A!ETCx{#q5bRlrp3c>#mL$+EWht7"
GLYPH_B85 += "}Bj9__`4}k^Lmt@WqGPj0TF=ry0XTva$%o&sB+{lo8&Z-H0Mp>31Gm)>hran+xi%YQn|CDI>TXeG"
GLYPH_B85 += "K_Bo*We3?}6XkreO`Mx4myS30+q@)fCq)8LS`8Hct3QC8{<58Z>Fr3n6cIntCYhzhg&J$!5BcYmQ"
GLYPH_B85 += "RAcUOm?<X28G>Md&u|nMN>Yd%l&4Ajte111NHS@lrnLEZm=KBT8G#dSCXiJu_Opy&6g_iFnQM`?d"
GLYPH_B85 += "PG9LN<;0w+6>xUfgLhgXDCzLGWUI<h|rVDA}AR`Nrbie6-g$kD&68DkF=Z$6oWIQEQgZkr$~et3N"
GLYPH_B85 += "#3JU0D+annrTDwWVDoe}`!}m93h1Prvx10Js7@u(}GCpcbYjS^7m~q~m(%MyVk#`c~GSGK<uj_ev"
GLYPH_B85 += "Mfh4kShU8hJQpjsb9gi%&23^4_1aYG@Oc%h?UDERJo9R1i5D|5$V{hFhUKOvx=s-Vi6kTs^rj8Q2"
GLYPH_B85 += "dK$aK-$t&xXLFKHfSLG@x-FjK-)PPKDnH!P<(gH38i3WAtoF}VRmm<lYf`65VJpj5q>`ES|K%d8D"
GLYPH_B85 += "IeGx-U>XdUk*qDKt?0neGjb6n+R`)1&?V(D0Q7nEm)G1_L%LNV$Thr_$B!y=on(GEDUV(n^u|1T%"
GLYPH_B85 += "FJvH>sOW_r$~tKAn5ZrATRz%aqII)kq3k&0=hiN=f?8*67+fOloybs2s#tM*IXV{=BSRJDw*$}e0"
GLYPH_B85 += "m@2Cvs1|FZD}hbC2GPnB<o7I8&hK$wX8}x94h22H#MSk{9%O2%v+C>Od*btxVDKC|3riZowtyA!n"
GLYPH_B85 += "E+XTd#zFpU>yG!wXj!ozzH7gA=ukhxF1Hc1puyJZb`Ucm9BsLY%{Sij4|#l~jX)y11X%iS+^*YgV"
GLYPH_B85 += "7u}U-(WChExqAj2pr<Ib=RT;<Ewdofc=7{Cr&>3?fX}P7MxV_CZA(0~1*aCWEtSVA#BK&%7`B6{{"
GLYPH_B85 += "9*8>O1N#(brPPXEdRdVoWb6FnsA`I|Wpl_Myk<VqNVRFQ|6|r$3ND=>0pKbnQ>o+2boz^vGqx1yX"
GLYPH_B85 += "S4ZpirGv2&lM>vT8OBI*bSY<&pio~5j3;D{f=}P^|_5E0gfVSJ}1>9EsmHuruqkLh^w&$3f(e7%)"
GLYPH_B85 += "XYZY&i+qjFY?qBuBCGQ)DqOb-dIM7MYB)-cX$UZzy%VrmV8nl%mpsCdT`!!jTl#DotBl*B+FViOs"
GLYPH_B85 += "L;TEC{L7}i^*hj(QiYb^@=Rr4%R{q-vpEqcEKsT6&r>3>LMMy+)sc6F9#7)-$sTbZ<$z$qPtg_pC"
GLYPH_B85 += "%3(vHygGZKFo>k*f8g(?IL?MRg%LprO+$u=-DTCt_q`Q?d79@L6B36xC;#BHsr1?z6VI0vkzq-f~"
GLYPH_B85 += "D_gFk<WXI%RUtG`x8^&h4IGPZ{56++?Q+jv*U7(#CiJvIv$R4D|Ef?ov5Q>jNl-_t;ZLnlW3fEtN"
GLYPH_B85 += "i`{!L=YQ?#U{1T=6`C1=KPth6lxX!;yf@F3A?6IL#_ke>bqC*qJa6t>(DmNpe{6F&cYZQzD*@>23"
GLYPH_B85 += "rFo8<HjxDppx-J8@JQ;?+t6!$^Et`C}cDl<FmkWvWu3d8905ZI45&wyD@6Pb^mE$jBq((B!x-!j7"
GLYPH_B85 += "U-eFCABnw3i|*UE^CUbXPv_^5)YEm(Iho=_Z7#6yxGOQ$y5B;DYWR|16C1K4J+GxWj8w;T;&Atkt"
GLYPH_B85 += "tJjA&LOEwjWHI`S3*c3_@t1VmqBw285y{)wLJmdfMC0pt5B1XY}uI9QRh{ArX*N_&~@w31CX0qaV"
GLYPH_B85 += "U`~jU@40U+qFx$6l8N}JnMWEge!E|BEPLg(EFsOsrz~&rYJ`&qn!?-pibze7*93!I83M-3$~uAHl"
GLYPH_B85 += "|ivtxmc?3`Yh!_!tZ^QJN5{?+NBj9-7aBoOGh+AzNq0+VJK2{P2Gm1wT*B6{t0s##xU*zHTSFghS"
GLYPH_B85 += "4}To?%404$at%7>fTz6604%jkPEW!K$>?p@4zrig}kU$MB`{jgIT2M?U)H9_f+gx1Lb2TvORYha*"
GLYPH_B85 += "6tf@<jvQm}CgWdJ5C#j6*p?Tv}KJ0KnL&6)-cIjf=%G(eQ@*Tj`y0~LNvwD`3tGSz_3Q7_-fP%cd"
GLYPH_B85 += "o^|G0uUhV?r(h^oLd%D%j1E5?I$d)gk0_BpSAnDTKmoHzFY+bzMPVr~%$0J)@@%&Yns2taF)XN*+"
GLYPH_B85 += "719wGFPBy+0@@GtxI4jztz7PI3^FG!mx*v1EYnAi9zEw8Sxc0c`kl<aucNtxM`;<fmno1YfA^KYh"
GLYPH_B85 += "sxih<?m_o_d-xgs&^kT^!n%HVgjwpHP5sjreFp|HJG%OCQ(^O|Dny2vVKh{u6(&w#frn6y9=J7=?"
GLYPH_B85 += "%%v$r?35>8<XUM#;Bw4=BpEQ~_t!gaWng37?7_f-3G*F<o4pdC0HUG`Pwfs(+r>Fe3?XF4fJX-*s"
GLYPH_B85 += "-Tm^jFswRim7rCYp;xZygE1|y1lG;$>`dj(4EE7AxmQ3Q6L7?ufwu&Sv{t90>(d=qVm!*Y?G#Dpx"
GLYPH_B85 += "^v6S;Nu{w!08In-Pl*?t2jw8e+Ng;Ax%i=r_c}o)JNtla;iE=Z+JSWSPR%UWtVIcO?+jVb-*q+@R"
GLYPH_B85 += "+3{gaX1glo;(ES(QLyhNwlHy+Uv|GXK|W^3OA56V`Z|<ucuE<Wij`<plB6j8^O=GS6ae5*+$e(-_"
GLYPH_B85 += "?I72#;^L?gDg^#6m6HT021bt1+E)Bi>VY2YOwkDk0lAbY&*11tYePxFy(Vp@ewp9;gnS+kxq~`oS"
GLYPH_B85 += "D7jQ!e#U0I45l5C-+6)Sc<54w4uEwh;G9{gqeFU=Aits+J&32+T|dHWS5lTp_DSM^XG?kJN|`qKc"
GLYPH_B85 += "-Ph@w16$8Cv=(yWj9yeTft^xG>*VG(0HXeu*CxZF<q7%ywEBTq`^#tkT99ArcrW{|`TSch)1Jnb!"
GLYPH_B85 += "(<;liOT%0Z6bc)yW<Y5v^C@=K6#Bho-pHTv`yv!<>umKW`-m^-Br?Kg4ZfXcrWZTWZe;^r~xyM_M"
GLYPH_B85 += "NCa6Wj*>9mPgf<(@Q9$8u960N04XL-vLrC#FR9Qni#k*y^7IN06{oBh(A<zE4GNff^36eFrSv);("
GLYPH_B85 += "S5I6eY}|?jUT+ZQpV#r(vp;+B6_l<>}e)3pH*ZFX2`|JdfFMI_AV2@e*25&jIcLv`owF}tn)k-x+"
GLYPH_B85 += "YPJ1W+waE(Nb0;suKll1xX|Q7@pOwiJ67fn^shW*f$wlwzv5w$KJ+rW#$)xP37HMp0!^Wvo1}Ec<"
GLYPH_B85 += "FkaqnnS$QiKv%mRNZ_$G8B!Dw+oiuuGk1T6(POebRA*$8oSt1m(w7k2m`^a2I+^1=Wg43{c~&#nf"
GLYPH_B85 += "K@+@#Gfd2^$nD7vaY&Y1DQ2XBb(kY5%INU!$9F>A5?|?)I8vB6j4yo8NZ&@0`W9GsTO-W&?b49Tt"
GLYPH_B85 += "8|BT~YC(Ek;J@`iV%f#d(N>QZ(Y!3ur3Z9HGP3-QN463E$L1^%#qxm&lqc1A!SG+n-yq;P`T<$~X"
GLYPH_B85 += "j~N6B6YFt%V84I_fP{KT1x7aj$eyZC0pG}J23eQc%PED;o&YV`9D9Uh{{&~ba0&zzag=cT7o?Dbx"
GLYPH_B85 += "0C&vO`ajY|W){I7woqZ>8ExnA<8TLzg7^21)Yt9VsixcVLoCN{1v+QzYFr&n?g7u|AiOsZGi%NgC"
GLYPH_B85 += "hj9&N2Ha8l*WlDczB@T|8aWS2>W{UX)-TCI8q_4VE>cWXQ7hPv-L=Phu8-C*8zM_4V*#;n(Lde(5"
GLYPH_B85 += "6>gi;{C!?4lw;;owRJrCgilD)vd7X{lzgT1elMfMw8$)b_2N=BbG41SSHjjrP4naK^>CVy}DNP<b"
GLYPH_B85 += "XS1gyaMqg%z$7L|984RVMX746&+=Knq?5qmZo`)HQcES!HINb2D*3y<V|~zz5z{8k_?AkJA=XvBS"
GLYPH_B85 += "+6*2Bq8Kys+^Hk!X)_>(wY=WT6tK-0<6hlR=p@Y7fUcihVoS58g+(2x|Vz`PNuxrq63Bl2w+PyTR"
GLYPH_B85 += "}!ZB3%Y^<mE7(!CX&V{3N3~%C%dN4b0-GmbV(F{%sHk|2FDA`dgTM4~AEEs|$yllMQ*k<p{+^Y7e"
GLYPH_B85 += "pZt01LPT{|oFe~vT&xDsg<EY?F}x=*O8m5dUC;+3>9K8Q1lrVy?2%UMGi*bcJx)48Zj^6F^`=$)t"
GLYPH_B85 += "%2}uxH8BCM>zv)DW-bBGUvL$?qIKi)Y_fU^vnK2}yQ*m;kIh2FBSX6ZR&Tqf@NaSkNU@Y;~-$=Cd"
GLYPH_B85 += "Z{c1-?Xc5dJ8X^A4zmLI(T}P($O%62s|gncT>&`}4HfsoYGh$kUGg-)%O|OE$f}U1{fQ+*L~|xHj"
GLYPH_B85 += "Kl}|HyFRL`Ltt<naE=)X~H$2kY5^+1Ke5yB6KsK%2b`GZ*3vT#AHPvxlEFyrx)`HP$wOi0pC?NLb"
GLYPH_B85 += "zLD9ZAt!S{k0I)$)gS@0P3p)7#%{WK_zlgqzvB<0C2rF#ibB``HG%HHnI!c#64)L#$2o`XwQ8vR1"
GLYPH_B85 += "J2&LFaZUwYRYVE9f+V8yO7|Cj2!EJkJ$D3j9)`7a@LX<+g9D1)LXgo9b%Yvwq4kM$cQJkKDPUGri"
GLYPH_B85 += ";6qitp`G+?5GVU24SC&hp<x=(df1r*@ur(~kkKLv>1;eX!V}rCtf?3&(@DXu?Y<M4)@ny}5;qv0z"
GLYPH_B85 += "Ytm}fngz-XjI~<ohhxe}lm#%vC4IvtJy?f83uL;rIA~vCFp?Rx*Cns7k$5D=5+(U07kMXvx}W9rq"
GLYPH_B85 += "2z90Z!^ZK6&qkKUiJ1+PE30lKK0!6jT<aiWCs}?-993jQ7F5Bb#oy>$@Qh(%04Bp!d0dS4f!`@pQ"
GLYPH_B85 += "!kg#NqAYGVOaJ#Xi2TRqH1-FL_5zfy>?367iW+9A{|*^SHNsv`CQNe<>0J^yW)U^f|EAIikmkmCs"
GLYPH_B85 += "5b04;{zv}Qj7$v7I~0eZt8@_k@OrpOk+f?8{m^v3M~$u{bNRYY>$j$hbTz7}YC#gEMm=dh({m0WL"
GLYPH_B85 += "l0)@`FdTqGJ(Rx|4=R+F7hRrXuev)1oH=n0atVS@#*}8<H8X?9&s!6O$l8nM6T0d7H!RXhvYzN)S"
GLYPH_B85 += "CfRu=ukllFML_ie{te<LDSj}EVnFk8*+a`0t&^iJ%gZh1?o@=4;^1<se&GG^U%F+6|ITCli>lZ3d"
GLYPH_B85 += "&ONRn>T1RNCx8V>}{8&jT&*1_rn&|&m8I3l@$LEi?C$Uae|$vGO&5#GW+uX&#cuyM<}%7dZLm{5;"
GLYPH_B85 += "rxn!DKx|Zns!FUi`0jpB_jj>2UT{UABwehR;7{W=Ygyfku|XAR2Tbw2lX&36p~(I=9MAek^1E!JS"
GLYPH_B85 += "iGFdmH#mx^6lqQPPkPZ(@q+p}@?qUp~<=0>g++=RmWgpo%{JaOy8!FF70XpGR{gvAB|gfK1dANti"
GLYPH_B85 += "torkt>Y4(II-@LQZW(Yv&F=%KJfNO(k4dSn62egER?(VCiJ4X3F83hB+pe6r3jN0uRH9InD$GA^C"
GLYPH_B85 += "Fp5ys?WiCN9X9BaHWSPqyJx#02;1!55ZJt*BhqR(t!+CL);6d6C|Eqj&VV7{a(@pYc=BaZitVtdL"
GLYPH_B85 += "c0w*8b4T1YjTE>YjGwv_UGVGf8({DB-mv>{ScJE$j=dU*v>%v)eC#PfJUYbA3R~;fj_=2h<LpY27"
GLYPH_B85 += "fm?p&^X6dV9bda1egPzk{#{I)EtveG%!_!J4u(Q^4*qL^1jk#Co41S~_J6H+BbrYtNc~!fb+McpX"
GLYPH_B85 += "+RJlOCz@51>j5dY&KYlcy$sE42}imU*nKAC#U&<&5tA(DY;6}zyED&7d@5%+xgpb5B+tkf$;4h;J"
GLYPH_B85 += ")qCM@xj;S&jz_9xbG^~=aQwohXsEc%%0wIIn;<mx9bP1dX>w=Uu+n|YMiN6PIUj&Qahw-~$0-o`@"
GLYPH_B85 += "2Yi9|xz3o(D4sCc;AT_QG!nRCXs$c0tqF5o<W^x$Ghgur_>;h0q4{mQ2Nr@=fKM`CC=$!LRF<qzO"
GLYPH_B85 += "6Cg~Fxg44g!or{%;d`rz@gPx;2o@95-ZWNr_TTu7Qh2Np&?&j>oP#tvll^IPqrkAyA#v$QpvfcK@"
GLYPH_B85 += "?l~Sv3vn+>8?Xq8ly-jnPdT-P~PT$)?p?d%!)b0FI6E{M7o#AK<MGuyh!FU|AgGx@x(dC_Rr13r0"
GLYPH_B85 += "WK*|rg3-~(WH6PI({wA>oc^uGZm@5Aw7e6-2Zzz#Tc3f3Ng-Q8yfQC6z-wJixOh64xTm7Os6sa9+"
GLYPH_B85 += "GX|Dpj>En)$d&R?b$4)YeXAKsx92!i<@B3)uCt(3+c^f2+s3Yyv^L^7h{666B)-egR3m9I8ZhkNm"
GLYPH_B85 += "-WiKX!MqY{7eYxxiO!MhWXYRv67n9CnK^Xv;+MHz+T-Mhe29?uO2iZkxfy~5r4K<F)TcL7^QgmDz"
GLYPH_B85 += "tR?^mbn-{Fm8Yc$QyA7Ircd(ro<!;C)^9hMKfNcDF$w<6&0^>ewbexaxCQi&%q{l*e*P{)d^9XT{"
GLYPH_B85 += "!+~A7PBq_X6z<00!VzKQ;zcW>3U9+&##VAPrLHW&z7vBsghJ%UxtRyh!HAp(Q2M8=rv94HIE*z>v"
GLYPH_B85 += "3syBAs$r&w*!X2d6N`5b;@vBS?7I~MfwIaWNe&EbbN`2UJya{V83#Y-OUK1`3*ru2r@Gj??pAni@"
GLYPH_B85 += "83<2psWI&B!b4L$!#P|=m`>|q}zs&}>Vg4_|F0e;2!=%72fIWC&kK)DGc#-1yxK4jxZs|o2?QSAy"
GLYPH_B85 += "m0A+OSo%kya|<{=S&85EXl~;X$K*QUTv06M9>hM8*&Wk|cY%$P@4}}(S%hC6DFkcJvmGIBr3O%iu"
GLYPH_B85 += "!1`b-vj5z8gnkc+yuPnaS-n;!6<78)2yJq1hiJH=l6PdVGL%v1U^Yk3prNY{}HHn=py%wr8LMr#K"
GLYPH_B85 += "g)85*___*aP~%wdc8hP@iInMU3BiZ9!NK%IOV@-ScgL-gaiCQm2ks&wb@~_$@wcIQG9|3<5gGmwy"
GLYPH_B85 += "mVCJA^#6^W&P1G#5mP?YO0(T~yNJ=S!Y0@_#LV`z-Di*f_VJtv+Z<uHOIg)i3!cSr3@!S+17TVi-"
GLYPH_B85 += "AYPW}8d<wz?+nJ(v_)fq}bJ!HkjoxG`jc@~XggFV%`!+@(Y;WebV|pQMhqv(pe!>g>0$x}nxhT-+"
GLYPH_B85 += "tuM6;_z!3L`J>oq#P2B`v3BRMO-WnmVl@KmR!6}e<X6x1)3S42AMb))+*ya;S+EO!ajg6ZKIshlK"
GLYPH_B85 += "7K?lzyV$K1@vl$Y5t%BCej5JP?w_k)w2V#LyX(&=N^@Ygv_!6<~kd5Hx=N;o5+7(V>xIVJN(EfyI"
GLYPH_B85 += "`Pz*2=yRHyEqOOOoog#oOP5`ws%lTMnk!R^WdXU}6XszcM4pJ%&945@&z-k3;VSY(X2F#`{<Q`!3"
GLYPH_B85 += "RIVwJv=UPt=kSP#3rNJRAlZK^O@?lzbxH1fj4OFmkLO2R<mo9)p4B@3f^3CZ9!G>6iw4gzfFbd*#"
GLYPH_B85 += "k=DA~5aFDH8>`V{3Y|tZXGI;nkzGK)dt6&YA|G@t11s{enk7I39ZWh4$q3|VUlM*)n1hk~CIT@>f"
GLYPH_B85 += "@}8E5sg>@2#_);T6}$}#?MF^NlCWq|7#5UZwXFrHz@4EZA#*&!J*lhokI;V<&+7X&77NX$qf|7J5"
GLYPH_B85 += "hAVrQ%@aegR@~sQiH@8GZ*Ld0ecusCz<bH6B^tCjprp%u0s)RTsIttB#-#Q0S!KVbUXb0Z_gC&DN"
GLYPH_B85 += "Wyp5VGHjgtfR0er(qiXvd9^@d-ZP=M2*AZ+}mo;YK35!Dg7vh!-BDSBLq*J}ZRU!eEr}TspmE07e"
GLYPH_B85 += "T3#=VCRM>xM!AKn1`8W_WkLbbt(XU!J4sqt)&!4l-Ug~oRa?J$Q{r-eFhpT<4SAmZ;9JG7n%Y$<H"
GLYPH_B85 += "BdT#E_TyHaYiYqV_H-i+ez!YgVWE<R$g6$cmhR&KSP`A<IC4SQ>ND|-xm=3fy7y7tonQ~>B0e_G!"
GLYPH_B85 += "8&2K89qjL03>zFiyKg6Kum<hEj?)jhab$AOX_>X3)!sMmkFG}sryc<F7p<(91a35=%x@+;G%~F5u"
GLYPH_B85 += "BhYmn11m)J@5svQ&XQ^3~*zZ)<12wLvyanvk&);yw4S{G8A-}=|!`1QsVej7+C-_AKn<?#>x%FP9"
GLYPH_B85 += "5lGOK_6v3UGF=FUdUvPMSkW?s4=r@R7GX+&JtqPU^CzZZm@P=I$i<Z{B=vJS~_M3wbBh<s&!oo}O"
GLYPH_B85 += "GmGwJi#Tl={QS~)!hwnHPWAO7Ax%GJgP$D`ny6@c%X2|fLrecbb`oZqROk!lIj-^fwiM1+UfcXkW"
GLYPH_B85 += "39zXlbcLI0A4nBG}Y%mmPr~d9;{L%P_;-DIC5+nXuf)V3pNBOAJdpEqtNA2`wL=72#L-cSNj9!c%"
GLYPH_B85 += "8qM@?fMcg%3xcCBVE2>!e#<2{7hu&tOH$|IS=*9fRx+fpPyb}tkTk}V3@``<!emz18R}`%qW6puy"
GLYPH_B85 += "YGFei}A}GwfoE;?vz%IqX5nNlbgc&@~qJUN#o|+ZM+-kufIDU<))(2l6hd<ViyRzJ>1-|J1NZ&UH"
GLYPH_B85 += "b!YFR-z5%4h|*1x8M74$7bXCvF<6={aieNW%wQu_e$PGU+P`GU4l4@A5w&KTp>ZE%V;(`@s;fgkO"
GLYPH_B85 += "Z_IHERrm`4Kz4426S#W^DMJZ~%0c9&<h(Q6I9V+F&p9(@76F&_ZT8pp;RDAc$aa-L?msb^>v^lVF"
GLYPH_B85 += "8C4l8eFr^k4*EL<w&6E=$3#9uV_8#Q@rbrNy+F?3GXjtg2fGvWzX(84uHbBqO=w3ZH=;`T3!G~Zj"
GLYPH_B85 += "#ocG`jL*5*h$xNX?<NN{<#r;2nu9PFY<^Re*1V6U;FCyVH#Y~xF^+o93FbH1!Ohj4?C!x-rZ5bnv"
GLYPH_B85 += "TZLKBY1_uaWEWp`aEcg<zKY$;OO_R=}mZJT?lpno2aXU85ELHGq=wE$4$}%9GRVk1|t~TM$S*eJ8"
GLYPH_B85 += "#Rd)Cl&r##wd3-=s|UugClEX!n=8UXM-~((o4E&8D#$lO0UrYV+a4VK!5B2i-~Hz_OVwA3Q{MF_m"
GLYPH_B85 += "+P45p2%G0po(c#~M=Fo5F&7y->@`mqrQ_*3&YGfEdSt7OSi&n$Sr<pXoYROsYkUl<Z*K{r@3%V+p"
GLYPH_B85 += "v3BxcySe=NIP5XhsdTMH_yTghH2@4`n<-oCE2sl<e2khDplRK<<AVMp^{tcPPHt+0Uwz)%Rn<pdT"
GLYPH_B85 += "N(@%8ZhCXkv}a(`G&IfYA~{OPG~f0?Xo264rg;Obd5PJI(mfF5eZlc>Zm^n!3A10YTH#hJ+;1V1y"
GLYPH_B85 += "a5(kOn{D?Z(Kckh5wdcf&b2DzT5Br<dp^BCqw)en%uToq0P|OA?W0TPeZiZtzeqj?XJmSX==i(qx"
GLYPH_B85 += "~RYOY;r}X8=v_R!VyFB2>`(U5E@`#*2T1dwN&e-wipu)>AP2{u!UcfUvU+Ep98NCyV?2`F^yxlQD"
GLYPH_B85 += "SGXva}I+3tP<Rw5O4;Q0wM!zQD(&Ek1GB#(l1ra%W2iiYS=djmHb*$s#U#1VBu4QH*&{Ag4o4(;n"
GLYPH_B85 += "kc=rrbZhnFcnIBIB$zt@8VeKHpno6J9Xfj&Wl>0TZsy9c`s&?R`%&K1f0$SBhq9;iT2tdFjSg^cD"
GLYPH_B85 += "F`ppW)I`S;lNIXQ##wwrxAA+04%-Z$c>A{RF7))EG2H-14~w@1`6s~`f`_D&d7VSNj+V6g{FqtwX"
GLYPH_B85 += "mg1mY=!x#zu#OuTdYPCT51}`FPh0CJ)G`g0kBSm@#`PH^LIDe&RSoiP1fJXjrCcqzQI=C($BsEs}"
GLYPH_B85 += "DbDGpl+0<FEy=4W=>cz_J|1FMqhr?_?~ib+BYU7vxufBXh%g!&knhjl24r1<*=XpWl4=06c^JX7V"
GLYPH_B85 += "7$c#K>o0Wy!(=WiR=&iBN0^W=~BFE_p|bQs&tKhKYLu^OK?&LNE1&wsFDw&9L-kU6!V@i&@5cOs2"
GLYPH_B85 += "08BAdMv?a9s6wP5L7I=v)<k@wg&a3T$Xa_f9%7r@9FpZyvd;#Xk_)iWYG=M4gl9>nFjKyT=;u&pU"
GLYPH_B85 += "^$|2ec=}%tW87ohWc8xaTb~UZ?9^2&J<XtlX+91M)c-a&TD!MVoZSvxpzG*NF#CWHw&P}c!>?H^!"
GLYPH_B85 += "fWBj>=25~Z({U>Cro^X)*>R{TX^RvfF_c4OQ^X7$C|+A+1jFT51`5l4g>y;d2TD%{f)r9zbMeD8V"
GLYPH_B85 += "y>q6G|*rXquk+KKyAYPKJl!#vETVI0Apdnilsxl_FlGeR0)v#+Sz}h=6q!?FR#}fo<<>vo7dbz!w"
GLYPH_B85 += "J4fF(J^%1+Px(47pH2x`@{_<sWb&nKf^YH{Ci;k(ih*{w||EwN5|<{}g<$>2%O4A2>jEmG6s$bJt"
GLYPH_B85 += "ZTd8T5C4)5?+{u~2WWWkS3xVc=&_-3u#Jc%<;P9fw=;Z3&0FAbzLI_zGqy@?JN7GcRpYQhNn4zEj"
GLYPH_B85 += "XU_I3*Dc((K)g7s3N2C^lB|aY`dx12uem4o7uutBh{nWH{7>NUARML>=MWZ#5U8Uusw<}nR(1*`T"
GLYPH_B85 += "Lnmd)dR`(k7CBNvG$G^<9`~f(Eilu;KL~WN1{U|+MR7Fjok|E(*4kUfujKCc&!Iuw%0n$+{9~jwL"
GLYPH_B85 += "{@%{odhiWC%Na@qjn48m&#W4kLr6_iR5xz}nLtuv$X_D;&iCUV%nn3B&_j0F6vFt@-5{?uWq`c^~"
GLYPH_B85 += "@?X;_Foe106NSKHKn0*nZgZK?Ii4D5<elVMY`;fv(yZn;mckWDG&hnAa3%kLEC_ao+4qUKkR9541"
GLYPH_B85 += "AXhk;D_+~v26DC7HNS^U7B%305y$f^hD8&A<Uqj=up&|}$8#`Vwt`T6_7hpLEu9e;Vxqh@7n^4~n"
GLYPH_B85 += "ufFkW=6i+$Grh+^uPex31Kco3Bx_L}Cp`oF4yS-RM)&XVLXiLRNe^`RoQy;@?ZALxhb;g>%vXS&h"
GLYPH_B85 += ";<&mA8{}mUS>aA-hy^vdrIrDLWj8?9)^2Pas|B4=6~K7gokaz@rh%;V_vWpAfrGUTa)c0jqrq4#%"
GLYPH_B85 += "<r*UW9{)<a*NEA(;1F2Z0OrbT@L_*5wC#C(!;=(+&voJ4{g&h#zClDQK{w1ZS@el2x2nK_*`lq8I"
GLYPH_B85 += "hoqA?}pJn2d6ViAdTbelg(?H3m-(A2}BDJi#O9U$tIKi?-+qK&6&p8$+PoooTK8*Q;5>ckP6PV5`"
GLYPH_B85 += "$!7Crr-YPWhZeogo1ZD{MA%HlwfzgA6L%oHjT>~`jcr%Bl+{TYEw`8p1NwVx_!gFZZk+<iP$po&h"
GLYPH_B85 += "nE=r-&tq*~ndn7}j<n55YRXKuGB&Lh^mrne1}D?t2gKFw*9d6FsSn>auAjH==V13j`$ZnK;7ARyh"
GLYPH_B85 += "lxHWR4jph-2&T8f&HeyN>u0@-$k=cdw8bZv+1kR<GpbE%YYV}gbt7j=GjiJW9Ocooj`vhd}ydq#u"
GLYPH_B85 += "q4K(-_|voA)KFukjcdlM3CJM8gnyXo&|+G_~f#*(Brb^`OI(!P^ZH=`-=xFVHk&l;*AAbb`<x3S9"
GLYPH_B85 += "VcRHISmM5C;PsB8|^F$ag6BKR40*X#&dWNNnkfgX1nIy=oC=VOrc3OMb)0k<4OON_ETN!j+4^2Cq"
GLYPH_B85 += "v546Er;r&ZC6WrW?&Y~|ltVXyAR)#Jj{crjFDG%CR)Ur!7d$44VXQ<gf)EvOil18tgwbei)b9+zs"
GLYPH_B85 += "&kf&ry5BZVKr4%?bcw3;)GQyiqCNb8=MLk%?b#%2EJ!96J$#YUSjPBQvL3*G82)6ya2NFqIQFAml"
GLYPH_B85 += "}z~<O<;d&*6oJdk!Vi|Xj753#qN$-xSi|1UFiSvOK3|`6VLJ%a9GR-)A&%D;h;T;W|UMFtp0d&xH"
GLYPH_B85 += "~U@oQt-h@uWsAt@EC%PQWtV&HY5Hr_p4hv31F6g8H-F-svt=G+-UNJ-{D$N`Q!iY$Wy3o_7XJACN"
GLYPH_B85 += "!CbhrBnD_KWs+b6bM@2caMb6r88XS$c1y=WDwEcWtSoKvs_3{mr^;{s?9-Gtzp0Z_}+5_4sO^lkH"
GLYPH_B85 += "SKcgXJqcO_a!NgVrqaCC^&<`ALhubdj@7g?c<$%*<|B#?AH5<S@HrO|KdzhI%G|(C79dCP@**y}Z"
GLYPH_B85 += "#~Tl9`<R(M^%XpS|E*h>@0`I*p85<y@n9X_QwY8G^!>mLo(8mXT^_{D-swO$oE(_fPz^sIbBD5z6"
GLYPH_B85 += "O!FDjhQ<gFkEFbfNcYJ)bxR1hqlbvQDG#%YK2Q^Gq4McXa)101DD%qdVMC043d#Uit<--h(J>T9)"
GLYPH_B85 += "aPR(~`lQ3<84<sAUZZIPyv_{d3F7n(^3~HDlLVGcK&l8G?CV?_3x3yu1sI88=~eo(EI(kk#iyTc$"
GLYPH_B85 += "o%><roP{C(b0k4%{D4+JL6e)>`0z4wt7Lv%S!s>rm`dY6Bt->}6GvsalXEL!b0lL^z3TnSbSG@Tw"
GLYPH_B85 += "Y36ZG{ApCj&ZhElWbhzWWBnUj%!R)qgL(`>&lFmBL11=*%>^JIp`o3xP?zemjE4fYX#=kcF5=|Bh"
GLYPH_B85 += "rK8T;9`vEfLX&f+NiY~52~BedpCkS-1WjHZtrazD6of7Q;l}90=HR+#c$yNV4n9NHO8t8*ZwB6&N"
GLYPH_B85 += "i!|CGpqJIu_an77Bp7;2-W>$sMs;5YAW-Ub^$b0DC6rq8Y(A>(NM7~hRO%?(NJ*^v1k}VAk_l?do"
GLYPH_B85 += "9TKXrmC77!BKvu?g#=*0<r6t+wgDi0un{MX5e=<Qejx+~&R6YmxuveucJ)`rPPD1ALDI!R$48&Cj"
GLYPH_B85 += "I9#3))OTI>u1>__>~H9)v@!yHtWcWC{F=B*`a>cD%W8*_sY#az%Lkw}2CZ|yPzOce}m!r*+Ii)=<"
GLYPH_B85 += "^f0vfCb==Kf_s(aX!s>U;KL%D=zM^&c>a%-3n}Y2dtk@%Wv8g)s*>2-(o*jMrnV)$#YS}1kX!0ek"
GLYPH_B85 += "$W~+fj&Z{FsP&~)AA$WbLwL?svO^q5iOXb%91`Hsuh0%5Gw?Do=o@uFcyq81?GUY-%>L1Clq_AnX"
GLYPH_B85 += "dR#lLJ_4jL^Ct}^fFWdS|DoT7g#!LV6^*1W_*y%&S<{sb>T^vZuJ>ax;SZ~?G}n5Z!|nUdNN?@(6"
GLYPH_B85 += "jsu%PV~6U}iY@fYomA{($h}{m3z|Ln^@AJDA1MjEGI_%RJko5qSg(fS<YpEUktiGr8Pv3nO=+wLt"
GLYPH_B85 += "^;40-5Aj9J$dRyF0eH5;>{DKu*e!`2qALo-87V3{^!EEu-~d=6-9akslI+@7z{zG%jLa~5bcV$6G"
GLYPH_B85 += "76u!XDT^EH}O~E!fYK*KcWQIjUwV2W2rr>GHL$h&MH$zisw6^dZS``hHZWu9oU6gOi)j7TZPf=JK"
GLYPH_B85 += "Bzr<F!!m8GIS5{?g;Ox3t^`-ztx&*i+C_$hRuRvLd!k&lDKzDdk6~XJTI*j+b6PZ3*mxM=l{N3O5"
GLYPH_B85 += "E>6|A{SBLcp8e?U%@@$&2BUsbh(bL6TJ(Xb_4GC_h@xto|f?1fGdRdg4R3_wo3i*P2s_{hyOrhp$"
GLYPH_B85 += "#RlSrGVpV0X(;p?jdgQOg)^=#<9;H#G~6;e4yifw$Y#J?ujxK`n8lul+r9-GQ5iTR7hvft%o0&Sx"
GLYPH_B85 += "xmTd>g-ltz)~rda~8eLGm*7GTy2uuWNKh#2-Tvp^&2xO<{an;P~X$FAihqCO&LfuLN<VjE^LM}Qe"
GLYPH_B85 += "C!1^d=!99KoEy;su2sF_;IK)LAo~E#$JAMEk3u4H-HZUN77C-}K2=*CwJGA_V4<7o#Z8-$1p8t~e"
GLYPH_B85 += "2ck&@MxRw1#|vW&Fb32Qf7pw_UuD-`9;-hIOoH<7!hhRjgyd_t66jac4fI$h+k6(_BdDjgqoqA8A"
GLYPH_B85 += "UVG+Y$Aw!tY^r_x>TscuXn*B&Tsc_F}sZ`$;bMOX&1d%eH2h-`3dK%*|v|g7r5^yOYb{&z$}Ak$h"
GLYPH_B85 += "hx@xt>W|5#zITM2dlan{PZKs~rKhYLb>??FU%4j=;Uj3}eO?c+hA;+v+GdyoT}6^|SB(KxFTtSp="
GLYPH_B85 += "He-`Ruk3;Ve93lP|=(mG&9C=oEb8$bXty`(wtfwVBfCh0S)D2$N49+RmgdqVJ>V78dtj|Lc;udkr"
GLYPH_B85 += "_7#b6PxkyCwnJ@*>d|k}&GClU-axey_FLD|KOV<FRd6LnmsT(u#KJ=Sm42<hzJP>#?ZJZl%JbR3g"
GLYPH_B85 += "UbnGZ4N-(<O+G*nFKJwo>mA&%_2#D<3tI~uP25}iJ?};Mu08Y8R>zl*t%uuJAa-XhqVZ;3*a)8Y-"
GLYPH_B85 += "3IhGTtMVbxm{%XduUs4bh*>8$~$xVO^?kAo1gjCkEmU(;aK_&jP5h};KFW}`+_eFYZO4dP6Rwn1Z"
GLYPH_B85 += ";>l8?%}2_8?q$AY5mv*Bq#02~IFa@H76&?g51BYJUBI3qxZ|=k?yEpL6d<9<~P%sH^#@J%#yAq^)"
GLYPH_B85 += "_x%Y;XV%^4d>vv}423GL?}Ly%6HGWrgiQ%|nngvJ4c==BxCcN^<)FJfxwwnc!9Bt3!E7(c6Za9B6"
GLYPH_B85 += "v_Tbp=L$QJ5-2~1hfQm%9d6-6BBsPLfQxyVp7d=fx9=5C--wnFK1UCY6w?g{q!R>I{R?ni<Aq3{s"
GLYPH_B85 += "q;tF(Y$nTleT;!VhMfq@)e4WX-w{~Q$C?^k;9L_xP_9P2!oL_DW$ObSJP;;G-b^9EEZ*?C!~V3#{"
GLYPH_B85 += "@^Y!MiG361`{M#AMDvk80X=>ho{4%oqh!5YD*^=1JO~|2cd%(b2P(ZH$icgU0&X0h&Vh?@L#`zIJ"
GLYPH_B85 += "_RJ;nOs8WqHJb4QLE~fxc}5_Y<OUE5#BDFQo%fxSG5>*xh!w#cP^O-ww135Q&mhjGGK#n&HbdZeS"
GLYPH_B85 += "3cmP|1ax1?QwL2&iPo$oDT5S;3Dh9LMIcdTFW(sTyF)q68$H)s?HFaTbk-T{=y9RuL)=!OFUID11"
GLYPH_B85 += "dL;##X?w^Fv4!*_!csl~%Rs&c+w*)$bj9weV-zr=(y*#<VFy~S8c6Wcly$!W)fRJ}XWn~dOL92F#"
GLYPH_B85 += "jSe;iZ&L%)s|M6Pjpi=?@Shvoe{h<Ofo_`)bd$67oWTs{4a;8)xK|?PCgcAciHmpNw<6-MODtnD<"
GLYPH_B85 += "M1)_3+A`$*7~I>55CZ*0l{sF1~`z-3zpycfv4fIy8Wj-)MqjR?dCMqMDteD0uAgaieF#R8oE4r8w"
GLYPH_B85 += "A4PM=V1TVK-G0*q#I~5(dZmyBc+yABb9xnqC^S9-+0F5^x6K-bY~Vq&Yp3fyTl9*Kl0h-9un1_z_"
GLYPH_B85 += "pDF{2=4^Ukz{U$&bC55a1x+&QBWtZnY?_uh~pMjwJ|NxqQ8^kD&yzwbk|=_OEYQ$Y2a2fPTXDc3R"
GLYPH_B85 += "r)!#)BRMS$xY6Az{4#d=UWdw1dN6ZGV-%N;FD$5Mcu2aMIh$G?%+q+IhEM1p~OZR(VS2@^U|N9V0"
GLYPH_B85 += "tLdLx;7)_bxnKj>{Q+X=TKD;>TwlRCZ5pCywGWW@8wSnYjIDx8Hv0`hgw6yV*&}P-^}#eB^b<O~v"
GLYPH_B85 += ";aY~npMNcU*`@y9d*3sXgeC=vYLMPX5oGa@Lnt2NkCam-{*yOjURt*LEngD^k{_0>iyAEqxP-N22"
GLYPH_B85 += "Z(foAx4tW3n{j1db8&zAzubG1(<?VkFe;kE3aFw`N&GgGZl*2i;(N29YRYV~Y5bu<_%g2d8#<`)~"
GLYPH_B85 += "-cv6^@YKm#8<c*oPSW8SS)VA^u`c>Z;yH_g>}nJssYxz(S0+-C)NV6b_mJ?MYBQ79OCB)Dp)&=yn"
GLYPH_B85 += "ji=HJwtWKlCZ~*hW2ucGmdLpvGa#O&%9+7ZEWomT76aF-acJJ!z-um4%SUutK5W-+J);eUtLa4i+"
GLYPH_B85 += ">HCF<iif;}7`U<e?3hp*Jdp-X)4-VqeJ4B~MDR;vkagXJ$Davt-S6Vx^`*hBJI5mIt*=FW5#rN$e"
GLYPH_B85 += "rF&J%-aa_Hr7g<zYsW9;`D{^oMp%Y1iM;^b#|q}^6shYySG}87Z^m8OU%nSba<C=dqcRrX**(En%"
GLYPH_B85 += "!npG;iZW^j9yqNI-<!SQ&>C-0S&J0Mgc@F&l+6bI82aHU-hGR)2vHK^m~r<2%PAt`%4hn4#e$Fn`"
GLYPH_B85 += "hAZ;jj$9UMtrJ~@(lcjw4xtLY2Gvugemg)#gDgEuv^4e#0MO*Q;z_FKG&W!1Jc9P;9F=(``9;%6c"
GLYPH_B85 += "BwGIg)h}B3mu3l(Xnsvc0zeJ)(<eU+~HXIVPd5uAQ%<1N$_$a(I4uC)42Gi$=V70Ct=S?$&)6D)J"
GLYPH_B85 += "vmwpqozU_CLf87ra2P!%Vwe-)W_uhjJ%^x`93bqem%bV=ylaGaLHZbWk*iwer~bliLInH{WF`DUi"
GLYPH_B85 += "x{4q;YO&cCK%zq&9jZi>IJ~rfbHAI1qq{)v+tbE3{94R(D<H+3j+2AD^p?U6wLoe2U^Z($RajX^S"
GLYPH_B85 += "M3n5_Gtg?V@Df4#qA~K4gC#L8+QxppYhHqBuL?17ifp=}lxBruE<Sr$+G+wBItJ1N3`o0zy$ITV-"
GLYPH_B85 += "km=Z^LewzH3OAp%iV#G!C&1Aeo+5yDVO&|=~q-W4|K)8|J7p>>#O!g0&{U<lN&Zw9~L>_HG(mq4f"
GLYPH_B85 += "qhu~+0v{;B0MtbiBGh$F0)N#`EL&E&K>t5gS?(n4uKuOH81sV&%<b@|@n7r>lW`FLPkbOU`2U4Hu"
GLYPH_B85 += "GcIC?!1O!ppCbSz`NW=qhky$W9p~Uekw&)1Le5D61fc3Ok1yChXKS68yEwuKK&7@Iu(K`?%(^eo)"
GLYPH_B85 += "fkBR5q(O)7_++Raa;YsYkiE*!K_VIczw(?K<uejZZs`K?K{)x4?k!(`Xl?&!-zfYipR4pKpGcn#D"
GLYPH_B85 += "(&Mh&}CyJ(+s42EZO!YQ@j`*WU+(o@#bOX=!oScJ&rR_jmcp;Vqqt5qhfGJ;d^ovYSYTr5LxEpzg"
GLYPH_B85 += "R=CbaQ~pMB77zTY2tZeP~CC<0H)GEQAF7AqG~E0@6<CQ)G;DW@0u*u#iArR206W`@zX;Q{-zQ^I{"
GLYPH_B85 += "bCO;fusFR*4rPy1CGLqU`h8m1R3X|J+3Ulzrc@tR2uJAu-^zS3YNh^%ly=mjU4c@<Pu7G%x+HsLs"
GLYPH_B85 += "sf}g95R<R3=OE%uwVu<On0(<OcH@eOb3_R7rW&!>dQZe}dzu{7e!`oLm3A*ST05^R@Y_c(fT83c@"
GLYPH_B85 += "e|rqAM4-HJp;Mla9`-Bj4+~2wS_aS9?b7i%Fl<Lw}Cl+$?RuTd2S~ka=6FboL`M-lNPlxKDP;ByU"
GLYPH_B85 += "EvxhQ&0*nHJ(-&ITr0^b$gxsV3}8Nv6{HvG@>l)k8A;MW8G5zUh_-LzoiALUghEF)u@y>W%w%EMN"
GLYPH_B85 += "#zQgVnU?;ZT^=Tlx|2vfcH();&4<MlFxiGxZkqd~Q$P+HQ`hHlt7Fl{L;Ec}@OCgpvF(8@}NFWb<"
GLYPH_B85 += "@999mDuiJ!`3|p#T!ZPORu;CS-bpuKZ@AR<*EZLk4*&48bzrS<8R)a&(V<;c;q(Psrmi$xWjQ#KJ"
GLYPH_B85 += ";;9dVQNwme@_e0?1W(hx1wq}eeMR}~w-m(w^e&OD#zOB?CRG^db+z=X?B&qB0?0Z=?+?<?u$b9SJ"
GLYPH_B85 += ">X2VYSm8kbgH07gW2rOxZ)UPm|c$Qx;vP}uU$znyhs#FKL)lLOf?jpYSpIbx+_61p$3XDarQM=A~"
GLYPH_B85 += "Q3$66ihj3vO59%{OxsK8k6UXhttE=G>rwQ=FI>GGu~Sz+PAXfpWXVetot(7Jeux8I5?;meQ|1^g="
GLYPH_B85 += "YfZ)g{Px__DI8&u<_jiT90xc5O!+S9D4SpOy8%%N8pABRD-4MfpVhqxUEhyjjl0wjv1NMw7CTj<p"
GLYPH_B85 += "#gcG{9C4TiwZTkU=N>V3?r>Jc<F-*C;5*?`pd8`FiaSH{qD=6R)M<nQtzyb_#u^UK&nei%#1eDw5"
GLYPH_B85 += "_t<Z6-buwcli)Gd=mPm%lA4<8kt#2r>5iMldW*=y^45x#&Sx_-=@kz=Dx@=lo6eNKBMAnuJD2H{V"
GLYPH_B85 += "43wys86~Q>f@}Le->TXxN)QFpAu-72#tEFonm~a^j9Cfxkj%g+QhT>&lSVHYXqV(>y%Vor*NsMUG"
GLYPH_B85 += "U3HyS4lUroy5s)+sHjs8jIEAs&ERV^yqE#C6muiT7Bi(Awg@Ql~I#VO^4||Lqx@l2y%GTwQdzu&}"
GLYPH_B85 += "85KS|Hdh}jxY{(KVLRCGD<&mY8Z9dO`%ZBK#+X$Rs;=>(}+mCB3u|K=p%Y2PWxD$lNZAbzSD)+@l"
GLYPH_B85 += "hTDp^#L}+}5l^9t=+%&RAz`(#794T~0x(%#$BjxEDib`oq9G7^3UT7>jO*@)lGP@We@-`Fw)Ili;"
GLYPH_B85 += "kCYo5U3ry=A2mMsmmT`wdWkGDjnQ=rooETheUx!>5{xS%ky0cMpnZFKi`R<c^cuG~pbBrt@~;)Wa"
GLYPH_B85 += "~(RJ69-gehb>iE*NRpoAT|brN!Od7#9%0ARka0!#+tkU1(On2C<uAgKtYojV8P~BF^F(h;{%jT_G"
GLYPH_B85 += "<d|0X!oq@Ep5N=cP4tULFtNIh1pf&dn?6Y)N#-GZcMF=kyvnJ48D3aXJHPpFuk2=HDs(#S3f~vkJ"
GLYPH_B85 += "!C^TbduWNt&eB%7E!qk=JaC&ojNl#svJ%@);+xzj61L_zEtF?WA4%$U2%P0U^6S0#?GmMFNqo=J*"
GLYPH_B85 += "?AIECn_$kUYk4crRDt29t_q$2rBH^X<ufx9(2)Z*Ob*WKxVP5S<S>;A0v_@rB#IF43jiM1tjoJq7"
GLYPH_B85 += "u~9{0DK)BLT)gCGZ$e8ubYxfGEAJx|Vs8M8A+!bbdL!|Rz=RI6Y)R@JdDV>Fii#zLKmlVsT6A&G-"
GLYPH_B85 += "uP*j>;TEB{4(N7+Vp|Rk}xH6icF*Ql6k%yjfy)_86I*aqcTi8f$9k+F$tAaa}OUYLv;p*552vs<h"
GLYPH_B85 += "=tIy6M$mG4U0u`w8+!MqP{K*pstqOQ1wUY^pgPZ7L>Ch^N7dscFNIS1({%G*#%m2i7QQ_bCTE|Jg"
GLYPH_B85 += "b<t0Fa(HV+7@`!N6a2hir}j#pAKe~}XUjdlsjsrfGi>=-~D8Y|DPAaWVv71;fL+Cdt-$bhokOHTe"
GLYPH_B85 += "fsWk*7=*MYM{S0CdAmpkcE$77#;H3fU)EjFTD`1;6WFU};0yHmYu);2Z43l^}dwn@Rk8L236EBwD"
GLYPH_B85 += "ZVpL%CwbXaL4PW(UJ|^7*n$_YV#Xh03~hs#ek1(`*b|l5hR*RY#PbUffjAS;>AEN+RYLX^b4}89U"
GLYPH_B85 += "i2G9Ursm{!fGT{xXP^6cC2Xre$kVD5(l*<kzUM+8OYj$s;a<MMem!_#^7wXC3;2P%r=L}!us|W*<"
GLYPH_B85 += "^&;{1nz;zZqNF3%Mb`1n8$2npc}?ixacBtXkT*vP5cBM0$n0guS+%OL5I=tduhEH0{b^!d4Hg!h3"
GLYPH_B85 += "FPj*o^K7e9*D<DIBT4pE=d(6We=;{_NIr6O{!AqI2zLJIaOcMv&q&amyXq+K4Q9}<RS>6Lit75RS"
GLYPH_B85 += "`KpV6(fkP57orpCf(wR?9y_@Ykmr>4MlaH`U)0oXKVLLAP*=T1&nqH!A#@?~dt5UH>xpYQrvIFLS"
GLYPH_B85 += "%;A8ZFsJlOOjC{0xpxKRpM=(K3-a7unfcdH_?3!Y#06Q`nA-BjPMPA@En;a|{5R`~gC;ampJvMHO"
GLYPH_B85 += "Gh#cjuogI&nTCzQJwq{O9Y%Xzvbf7<=CZ2AsnNaz#-15rm-KRoiF-}9xh%GyVNDG+*O^2xO7e6)e"
GLYPH_B85 += "CO2U^^g>9kV;2D@?$8+OR_5L6wLO^R7VS4NTU>3lzbL_v{~_2G1(9BYKL!^Y{dsyPYu$RztSO1Z{"
GLYPH_B85 += "P|#tB`v#!J2^F;2WEelfS`TGkC1C_aqCFLn(xw2K20^uuLXLx<Q;^m6fQ>D67ZA^9T7)wSnu+UP@"
GLYPH_B85 += "jS*zjmh!X6H!=gVONp>o~7+RF0G~8DmM+|tG)sV(Cb<oITcCiqL2+<ymYnn0q(vpn4^;Bu3dE#4C"
GLYPH_B85 += "p^$!^w90QqH5l?y=-+;!8BR?+Mor{$FW$MwSClBtzn+1Fz{Utrq;Cwn?1vppjk!;143cBk2R7^it"
GLYPH_B85 += "YGoL3P2W))f}l2IQDydXvecYwkN~GtYh^jLuZJ6k3AeaTqyn#I}h1av6Ijufw9T|$%z}s5Zsr1GT"
GLYPH_B85 += "a>do$cWIdrhrR0XH5RhzapaQ$6r-VnGXOfUv87d+I9g#fnssyP(6rt+jN@FNqb{65d!r)*lc%7WY"
GLYPH_B85 += "G}6vs;}fx{|xD(gBXL1v8=7{w4K&O42#-c{W5wQBt@J_X!F=z~d)xgGGtrWe<qhqV{nMZ4LKW0Ba"
GLYPH_B85 += "!`teJxi%L*s=U<2H8^~HYS8z0A-Z_8$7rwbktWOx*Z3@16$x8*4#4feWtBhTRPBobCe@g!hnQKS}"
GLYPH_B85 += "JY4##2eK0<623uI?v9DZ$R8QyMI_&kAkjP3u*+}oZdN%a=vm{Yv|fDd7l9_@SY3$yHof@HMUSicN"
GLYPH_B85 += "IW6LP~cb6o;LAfHrk(;Mmt?Tm0))<L4~u1r9GN^(NkM=D3|0{(YSl<#k=<SVk&p{`<L7;@jOf5rI"
GLYPH_B85 += "B#Wkb5zWjeGhLLX;u;OKu9ZpxRp;(00@OBi~i!*TgPA_Y|ff!BoR)QTq$Hsgm?$V}4HQ&u(Yp_xR"
GLYPH_B85 += "C4*C6F!dKug6@#0i47SSG!{P=h|CxEjm=O{QUQxb>cC8)K3AvX^#@jYxw!p3Eze!d1zh;KZM5bq)"
GLYPH_B85 += "JB~Jz^IWOqHd@v~S5&MC=+yFNXA2N!^seBYNuIm5jlvJH}71FD-svj?`MqoFg+OY4q<wI^dHUY%r"
GLYPH_B85 += "P6ynZk2*3Q#hM$%KoS~-2{(T50=4uYRB=V&9C8a3)80M3%L$D*6E*5iE(8F`+tdry%5mcOyaMc1Y"
GLYPH_B85 += "-`3zh+T%HvQF2y%Q2z%71s?@WsX0qz*c1|%LwO%ObOSOP6b6iE}mZCx=tcDKV++_p-t0#Y$L?<gq"
GLYPH_B85 += "x$ipE}{aqATRHVl^gq9Y{dfmwlRkNF{a@yTlMLDj^MfgY7!zC&h;>X0Pd3O{5!GZoq^&r}GG_M7W"
GLYPH_B85 += "u9)01Hs?XMJ%A}TV9e(YUrw^{VKDrvi--q+aAEMa%|z8XU`=PZxY%dClNwwn>#mMEX?h)F-@V(d?"
GLYPH_B85 += "Q*h~93OZ%X4v!ERk=QzESOutptu(UM(m!z9hs)>XGp$Y~vn5vFdWM<M2Syd9W3v(W(RSuExLanl%"
GLYPH_B85 += "wm(XEdR4ZGN3#Dy9EHFt{YFs~6*kJM-j(dcf*3LAM)pa_x;m(wD~j61QXHkZv=Ni(qMKH#kxZ0q;"
GLYPH_B85 += "sH2HtZ_W$|AwcZt#}fw(iT+z!Rh{f;<NWs9V^(0>%xY@A(rFwrC-rjpkj1TRcikAxg`v4%D-lEjr"
GLYPH_B85 += "468xcn;G87Tx@(HWuwVwtSU)YMe6vZ~pMOJ#QZA*Qc~m;T~rzxpNgs=hC;!h8aCFkzk~LaB|gX}o"
GLYPH_B85 += "v|v*?|mt;z1lVVj2Km%Mrs%gPkj8RI8ih!<`^<G6SnS@j6LtbB*$79i`IIHrK@AWe@EjL7%~FPoP"
GLYPH_B85 += "j58KNTl$vTFuYfz@!ONTwUb5X{s^Sca(H_7IKo+o_xM@WmQG#Vm8zEoiD4C~|G)M@u4Z2oOK<e+q"
GLYPH_B85 += "-pIgeoi-f~vMtW#{nGNUjtir`V-?qT7lTcSjL`51`PA-`Nld(O+lilP-zqWUObpJu*82uDxF?GsM"
GLYPH_B85 += "NaXo_aXlhK9pbcSpE%E=*_E9QMhVQcqCOfuXbmZo3YH3Fj1^ViM=mCs{o0`7%wo(l%23EvS<rE+P"
GLYPH_B85 += "&6F)#^p{&u9DO(T)t%<P;)v#&rpAk&jV^UtBk-qO9jgERrg%aU&kfzF`r)1~G&WAxp##K3wDG^5{"
GLYPH_B85 += "pA)?Uo5a-*j0RY5ryk+;&7z;VIHqbZ5q@zc;Fjz%Py=+|_(G#wr0AkreEEs$PyN6|^F$DkW1>yj%"
GLYPH_B85 += "GU$v;tE{E)z=3-%@2B95-OoJzhygI$hMwW3g#u9$CZIL4^G$sU^w^H|3CFOpN7S9$H))W<R9poEk"
GLYPH_B85 += "u*EJVV#V*c-YDVPLOrtU$ZcQrdv$D2WnPH6tR;t(l=S(6J-x=CWR7d~cFN+D-?(ZpW3D?&e~b7tE"
GLYPH_B85 += "wI6~Z%KP&+4kTy*F%b;ty*J$#{PUu-IVXG2!@Mo1+MTs5A$miHO|mmmkiUp$kABL{M$ZS2vOg_mR"
GLYPH_B85 += "86|sd{jo*gV~r=49vyN#)QR;YR^&Fc=F!+-DF4Qv$42;3!Ag4V|vSpkm01LSBeA;A}!b+FTFPAf+"
GLYPH_B85 += "6c0$BpPt$79E(CjOa^C#pLBY>nc@?I7`TLzLsF~ozAa|(Lj;BI4jk7bf`5}H?{xrfL<M2{hNpseU"
GLYPH_B85 += "rg*`~N5S}|#V!u*Gh%?0?=F_X33gT`-fQ6h;CmDj46US-aIxyF~dX4>%R=zg_WxXGguJAQ%m&~}k"
GLYPH_B85 += "cYzC4oa+i-Z7pjs4f6b1%P;m4tN79*r;glS=D5zk^?Fty&VI)vCEBUjgd)mW!X+R*43-;^^p~X^4"
GLYPH_B85 += "73^F$`c;ghj=(YA#cr?>!t0IG><p;&gB3@FS#W1dKa5WundZtNoO=aIf;~pBf)l<n<u`8-DDTz0b"
GLYPH_B85 += ">nhoJlXSq3IQ|*9=6HHN+L6PRTpUHX!YlSQC%e{Ai4c=iA|Uuv`+Lk&kQ1nB;3?5;P?je||xJL0&"
GLYPH_B85 += "X3niI*1WQY6sB*%ZOnCs1;(;+78hLf`(hul<yY6eeAv`0;zU0&CN`2?8fn|_$;2ij6_tE|+Z$98q"
GLYPH_B85 += "ktl`_4#%I58d7W)<)(JB{%CIA_?MIW@j(ehV$#`-u+hD#`EAi1*?!PAh*eI|qz9^&P^r{hiWFno)"
GLYPH_B85 += "*xp>aUpO(1#^Y&S0-CgGg5#=)hU$^RL{Tx##E?_&Q)gY;yVF=o?wEnJYXtX^n$!OmetTp8d+9af!"
GLYPH_B85 += "R)O?PCUhySEQp#--~eL^dYbm&jr_4Io{s8w}jV%_2jR>S8(^TO)O5)RD6EoyyNp*%l5*c;V9Slwi"
GLYPH_B85 += ">W03S0JV+_zLr1i1UOJdOJ<3cYsp|9&lSkI<gDTL9b{KJy>;OGkn*_c*XO7u7s>I=<-l$6j!L8-="
GLYPH_B85 += "xd!Twv6KfiC&r6%Hen#X9SrW3{CU!->4%YN%Jx;M28ZTGux<Hn^TdvlTAx;jN~G@y-$k(g}Xo{vA"
GLYPH_B85 += "vd|@x!m3J?jT4<%zkKcFE+iS<er`Ngx>o;`z78rji!w0|HFYP-9bI-fkn~QR}d%<-v3Mc3b8S=CH"
GLYPH_B85 += "2Ph%@VyiJQ9lfHxS3bCYY(*@q3*=S7tyRFwpSO(_BfmR}<AS}hXpri%7X}9R8qdMrfdSZu?76Rh6"
GLYPH_B85 += "!sb}0J{(N)9j5!xov7=)X%<+ALWZR+yJ(aoaL7vFxBjf+Ai-tm9*v4j|a^Cbi$IkpQijc_fu!_+)"
GLYPH_B85 += "u6Hx$I3vg{D6H#mkVp`>g%qs*|~&I@eqb4LtHG<XsFI6WpL$^zx+ac(?@Vb%Dyo{`@w>XDq}148z"
GLYPH_B85 += "=?q#bb7{`|@DMYoE*(CN3IW}n`-XF2uLUTJq`?h!dpJG9f~d0v<2S;xhF5$IP&J0q_H7;uz(RHIe"
GLYPH_B85 += "Cc)`6lb!2!i=Jr|U+Q7cOH!$nN_}@#S)nK;pnbpH~;%Ce0w#VlAfXlt;hx$2h1mV)8Z;tq$y5y1H"
GLYPH_B85 += "T4d>PWPIN3dKbtLz)ZeI{TF*{QEu0_;M^O5Z?&)8M-AtD{dQTn`=VQ3yv*wO8Cd^F_c+5z!A?F~b"
GLYPH_B85 += "RO_m4gvgvkbfQ$pm$JtWAPM;k#8X1lRl$3>5R2Fz0LXXZtl$NiAjFvn)%nSz&}pAz5`>zofn1{1t"
GLYPH_B85 += "{C)mCUS+bgwIHFIeX0enVu6DiID}!_m40dik4&sC;=fGfO*9aO`)5M|zB>e?cvPW<V#DHZA<>KYL"
GLYPH_B85 += "?QrdgJl;8I71z!3r4Q81SPkNF?jvu7f~=TX{Hn<kh26K*ax&H8K06My~I_{yXo4|7j5E-fZ5-Nd%"
GLYPH_B85 += "H*_69AH}%|R_;wR~o11!ePwrOk87&7}X>eYfGkX|k%xirXgWR*M9xMke6hBQa99h=7bT1si4_-96"
GLYPH_B85 += "u#bCAm&0ZMtM$(8+jDtut5(ZezehQYW-qZ7(`$p)%SoYFO;S+#<HoSu&(Wev%xGDvl5Z;Jd*oL5t"
GLYPH_B85 += ">fYE4Ts&_SOy$eCC&nESblzA=yJE~=lJro%7?u<h-qlhU#N3|9qg?^Q7q;iP$wyjp9}J5^O>*7z0"
GLYPH_B85 += "<IEre__Ivv0dEUx!P3;cQCathI!_H>hMPAKXM}OUsvN8PV?Cm6zI|Uc2zZX5&@Y?#LkFw@t<?(gi"
GLYPH_B85 += "n(k)9D{_u8$w50r0)3!9V=mmxKr)(}}wth1Cfi|mDEj;OVGUguw7*#+9DMS2`5v!`~SZO+{)_a$>"
GLYPH_B85 += "}{09VNn_|+3ZP22uK-`o2%w~L+{<x`H&)t4G_z!-4`XLWL`)nq6;qFpexty%L_UiDh{c_O!7C!oO"
GLYPH_B85 += "oiiQdrfJRl25RIFSF@#SP0ur>+;k>wS@ZV5JLZ!~!RC)$f!%L|>9QYz4B7jwuxA(%-!hlk-!I-AK"
GLYPH_B85 += "HjP0$QHuS#Xl9;ezpG!8U74En(S&m^ID#RJ#VwE%6pv#=jx-@qb^!*(oorpWixCsT}cYKrk;YOOA"
GLYPH_B85 += "&AR!HMJQ8!#0LFw(;eYIRvwwis-1nnUpp^X_Sin##lIz@)kTvTt7BQ=1GG-*DBtxvF=JWhtLUOux"
GLYPH_B85 += "C&^lhj}eCs**=o|>=*jD%KGxO5Q7&B(od>UU4ywkU=mGK62j2JIKuK*6&Pm7p&s-|gjIk2T$Su68"
GLYPH_B85 += "tKup*5>>GxfWuKk?f10|wkfy>g{O;GCIhU4_kb)?QsM)d-`=LhURewTcH#$keLc&g6xNeMfQ;AxG"
GLYPH_B85 += "E)q4{Me0QwyGXItavDWyKV#FSb93hMZ)Z*!I#8GEd(Sz};BYvc_vP@x`M&c$59fWJPe#6kN4RQ*s"
GLYPH_B85 += "~=KVfbxLYu_CaSLrdYR-0iW0WCfrcDP#0mw<E#Yg!qP%w3lXYy1@5XuwHGpVO1;G$&m$U%~kvBJ@"
GLYPH_B85 += "9>M@S8B)DhTI&u#4R)Lgk`4{gKU#f?4#Oz8_Ckg(Qep|CANUSu`gnpnH+I)|li?+0u0-hMa<pCoN"
GLYPH_B85 += "vtlA18Aot&lO?n3XdaI>xIZ*oWYs5qqgXps4kE-C(_OIWGbu|tj2=v;QSt)u@8Gjel~&?Grq$3-A"
GLYPH_B85 += "=4)sNwdS=*!=7(0kt4GM)x$(+mBD@H-mOku=_16IS{e%v2cgPZURRXx`@7Y-Lg98nsI?@x_D7tc)"
GLYPH_B85 += "lWwBZIuasoV;Ocg8Qywi8vDtlmSzS0=U|exK33-d)-Hv7UD4c2K5$CiNG97jnF~YE3YXFp2I(qmm"
GLYPH_B85 += ";ziz7vvSk8e^s<Ym!jRZ@EQD*TMuc5p*?}L05w^JM_S4mDB(;r3W(LOI@GSlKs3>&p>Lj-Vg0!hf"
GLYPH_B85 += "QRKHZ@@kJ2>&pClFhkKsav)8M9l}sL9s7lTF1}*9AIb{QJN1b~P*(@=rR4hte5_fchwQ$qDGqMT_"
GLYPH_B85 += "|YALI^@;p0!E5FP}dvkp+KcD)J6QSW|VGE#}xj}UZYbP@Hx{gJJV!}(~y8(1ROoZM9u3E(@OU=UO"
GLYPH_B85 += "z2$^6_!%}o0RztnXbnch-E}{>{q&I785QLbuT7q7~qVs2tQ6T5_l5DG9?t=Wm?B}@d;*nnEb(c|U"
GLYPH_B85 += ";q;QctJFyg)c_I;l#&zmqkTC-^O{LEdch~VHV+q78g-c}Zt~r7#K>wU`6j?ze<nR7Xi)8SoTbK?I"
GLYPH_B85 += "qB@SW|C`de42J5s5qTP2hAQU1YuVitC{4V+~z(`gPBP@<f>4NyKJN|^O{LEn&PAM6%(Ct&lY>*-Z"
GLYPH_B85 += "D0cjnho>(Vr26&<4GPQpt5N21@m|W|AATb058Mt0AjnY*sPu9Hs2rnn^CYptv*VQ1<vI6O>w)L2i"
GLYPH_B85 += "V9f@Ic?"

# Supplemental glyph blob: LB11 hyphen, which the main bake's charset missed.
GLYPH_EXTRA_B85 = ""
GLYPH_EXTRA_B85 += "c-nLKi8N$n@o_RV<Yr)G)MemjVEq4ynTdh<{PURrOEm_i"






# ---------------------------------------------------------------- glyphs

def _parse_blob(b85):
    raw = zlib.decompress(base64.b85decode(b85.encode("ascii")))
    assert raw[:4] == b"GLY1", "bad glyph blob"
    off = 4
    nfonts = raw[off]
    off += 1
    fonts = {}
    for _ in range(nfonts):
        nl = raw[off]
        off += 1
        name = raw[off:off + nl].decode("ascii")
        off += nl
        size, n = struct.unpack(">BH", raw[off:off + 3])
        off += 3
        glyphs = {}
        for _ in range(n):
            cl = raw[off]
            off += 1
            ch = raw[off:off + cl].decode("utf-8")
            off += cl
            adv, left, top, w, h, dl = struct.unpack(">HhhBBH", raw[off:off + 10])
            off += 10
            data = raw[off:off + dl]
            off += dl
            glyphs[ch] = (adv, left, top, w, h, data)
        fonts[name] = {"size": size, "glyphs": glyphs}
    return fonts


def _load_fonts():
    fonts = _parse_blob(GLYPH_B85)
    for name, extra in _parse_blob(GLYPH_EXTRA_B85).items():
        fonts[name]["glyphs"].update(extra["glyphs"])
    return fonts


def _derive(font, factor):
    """Downscale a baked font by an exact integer factor (box average)."""
    out = {"size": font["size"] // factor, "glyphs": {}}
    f = factor
    for ch, (adv, left, top, w, h, data) in font["glyphs"].items():
        nw = (w + f - 1) // f
        nh = (h + f - 1) // f
        nib = bytearray()
        cur = None
        for gy in range(nh):
            for gx in range(nw):
                s = 0
                n = 0
                for dy in range(f):
                    yy = gy * f + dy
                    if yy >= h:
                        break
                    for dx in range(f):
                        xx = gx * f + dx
                        if xx >= w:
                            break
                        idx = yy * w + xx
                        byte = data[idx // 2]
                        s += (byte >> 4) if idx % 2 == 0 else (byte & 15)
                        n += 1
                v = (s + n // 2) // n if n else 0
                if cur is None:
                    cur = v << 4
                else:
                    nib.append(cur | v)
                    cur = None
        if cur is not None:
            nib.append(cur)
        out["glyphs"][ch] = (adv // f, left // f, top // f, nw, nh, bytes(nib))
    return out


FONTS = None


def font(name):
    return FONTS[name]


def text_width(f, s, tracking=0):
    w = 0.0
    for ch in s:
        g = f["glyphs"].get(ch)
        if g is None:
            raise KeyError("no glyph %r in size %d" % (ch, f["size"]))
        w += g[0] / 4.0 + tracking
    return w - tracking if s else 0.0


def wrap(f, s, width, tracking=0):
    lines = []
    cur = ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(f, trial, tracking) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def truncate(f, s, width, suffix="\u2026"):
    """Shorten s (at a word boundary) so it fits width, adding suffix."""
    if text_width(f, s) <= width:
        return s
    words = s.split(" ")
    out = ""
    for word in words:
        trial = word if not out else out + " " + word
        if text_width(f, trial + suffix) <= width:
            out = trial
        else:
            break
    return (out + suffix) if out else suffix


# ---------------------------------------------------------------- canvas

class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)
        self.fill_rect(0, 0, W, H, PAPER)

    def blend(self, x, y, rgb, a):
        if a <= 0 or x < 0 or y < 0 or x >= W or y >= H:
            return
        i = (y * W + x) * 3
        if a >= 15:
            self.px[i] = rgb[0]
            self.px[i + 1] = rgb[1]
            self.px[i + 2] = rgb[2]
        else:
            self.px[i] = (self.px[i] * (15 - a) + rgb[0] * a) // 15
            self.px[i + 1] = (self.px[i + 1] * (15 - a) + rgb[1] * a) // 15
            self.px[i + 2] = (self.px[i + 2] * (15 - a) + rgb[2] * a) // 15

    def fill_rect(self, x, y, w, h, rgb):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(W, x + w)
        y1 = min(H, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(rgb) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * W + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, rgb):
        self.fill_rect(x, y, w, 1, rgb)

    def vline(self, x, y, h, rgb):
        self.fill_rect(x, y, 1, h, rgb)

    def rect(self, x, y, w, h, rgb):
        self.hline(x, y, w, rgb)
        self.hline(x, y + h - 1, w, rgb)
        self.vline(x, y, h, rgb)
        self.vline(x + w - 1, y, h, rgb)

    def line(self, x0, y0, x1, y1, rgb):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.blend(x, y, rgb, 15)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, rgb):
        for yy in range(cy - r, cy + r + 1):
            dx = int(math.sqrt(max(0, r * r - (yy - cy) ** 2)))
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, rgb)

    def ring(self, cx, cy, r, rgb):
        for yy in range(cy - r, cy + r + 1):
            dxo = int(math.sqrt(max(0, r * r - (yy - cy) ** 2)))
            dxi = int(math.sqrt(max(0, (r - 1) * (r - 1) - (yy - cy) ** 2))) if r > 1 else 0
            self.fill_rect(cx - dxo, yy, dxo - dxi, 1, rgb)
            self.fill_rect(cx + dxi + 1, yy, dxo - dxi, 1, rgb)

    def fill_poly(self, pts, rgb):
        if len(pts) < 3:
            return
        edges = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if y1 != y2:
                edges.append((x1, y1, x2, y2))
        if not edges:
            return
        ymin = min(p[1] for p in pts)
        ymax = max(p[1] for p in pts)
        for y in range(ymin, ymax + 1):
            xs = []
            for x1, y1, x2, y2 in edges:
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.fill_rect(int(math.ceil(xs[i])), y,
                               int(math.floor(xs[i + 1])) - int(math.ceil(xs[i])) + 1, 1, rgb)


# ---------------------------------------------------------------- text

def draw_text(cv, f, x, y_base, s, rgb, tracking=0, align="left", width=0):
    if align != "left":
        w = text_width(f, s, tracking)
        if align == "center":
            x = x + (width - w) / 2.0
        elif align == "right":
            x = x + width - w
    pen = float(x)
    for ch in s:
        adv, left, top, w, h, data = f["glyphs"][ch]
        gx = int(round(pen + left / 4.0))
        gy = int(round(y_base + top / 4.0))
        for yy in range(h):
            row = gy + yy
            if row < 0 or row >= H:
                continue
            base = yy * w
            for xx in range(w):
                idx = base + xx
                byte = data[idx // 2]
                v = (byte >> 4) if idx % 2 == 0 else (byte & 15)
                if v:
                    cv.blend(gx + xx, row, rgb, v)
        pen += adv / 4.0 + tracking


AUDIT = []


def audit(name, allowed, used):
    AUDIT.append((name, allowed, used))


# ---------------------------------------------------------------- content

STORIES = [
    # n, headline, standfirst, city, region, lat, lon
    (1, "RUSSIA DOWNS 1,017 DRONES IN ONE NIGHT",
     "Moscow says 500+ were aimed at the capital; 105 destroyed on the approach. Ukraine hit three Russian oil sites in reply.",
     "MOSCOW", "Europe", 55.76, 37.62),
    (2, "SPAIN VOTES AS FAR RIGHT EYES POWER",
     "Polls open 09:00 CET; PP ~31%, PSOE ~29%, Vox ~18%. PP+Vox projected ~190 seats \u2014 176 needed for a majority.",
     "MADRID", "Europe", 40.42, -3.70),
    (3, "NETANYAHU OFFERS RIVAL FIRST TURN AS PM",
     "Likud to meet Eisenkot Sunday after the PM offers him first turn in a rotating unity government. Eisenkot has until 6 Dec.",
     "JERUSALEM", "Middle East", 31.77, 35.21),
    (4, "THREE HOUTHI MISSILES DOWNED OVER RIYADH",
     "Coalition intercepts one missile aimed at the capital and two at the Eastern Province; five more downed Saturday. Houthis claim five attacks.",
     "RIYADH", "Middle East", 24.71, 46.68),
    (5, "RIAL HITS RECORD LOW NEAR 3 MILLION",
     "Iran\u2019s currency sinks toward 3m per dollar as a US blockade bites; Tehran threatens to break the blockade.",
     "TEHRAN", "Middle East", 35.69, 51.39),
    (6, "TAIWAN VOTES, CHINA VOWS REUNIFICATION",
     "DPP doubles its cities to 10 of 22 but loses Taipei; voters back scrapping the nuclear-free policy. Beijing: reunification \u2018cannot be stopped\u2019.",
     "TAIPEI", "East Asia", 25.03, 121.57),
    (7, "SCHOOL BLAST KILLS SEVEN IN KUNAR",
     "Explosion at a school in Kunar province kills 7 and injures about 100, officials say.",
     "ASADABAD", "South Asia", 34.87, 71.15),
    (8, "ISRAELI STRIKE KILLS TWO AID WORKERS",
     "Two MSF staff killed at a Gaza clinic; the UN chief condemns the strike. Gaza\u2019s death toll reaches 74,746.",
     "GAZA CITY", "Middle East", 31.50, 34.47),
    (9, "NIZHYN TOLL RISES TO SEVEN",
     "Death toll from the Russian strike on Nizhyn climbs to 7. November is Russia\u2019s deadliest month of the war \u2014 15,031 troops lost in a week.",
     "NIZHYN", "Europe", 51.05, 31.89),
    (10, "TRUMP GOLFS, BLAMES \u2018ACT OF GOD\u2019",
     "President golfs in Florida and blames an \u2018act of God\u2019 for the ruin of his East Potomac course; he also demands a probe into revised GDP figures.",
     "WASHINGTON", "Americas", 38.90, -77.04),
    (11, "6.7 QUAKE STRIKES KAMCHATKA",
     "Magnitude 6.7 quake hits 62 km from Yelizovo at 188 km depth; no tsunami threat, no casualties reported.",
     "PETROPAVLOVSK-KAMCHATSKY", "East Asia", 53.02, 158.65),
    (12, "FRANCE FALLS INTO RECESSION",
     "France slips into recession as S&P shifts its rating outlook to negative, keeping A+.",
     "PARIS", "Europe", 48.85, 2.35),
    (13, "MACY\u2019S 100TH PARADE RETURNS",
     "New York holds the 100th Macy\u2019s Thanksgiving Day Parade after a record weather delay.",
     "NEW YORK", "Americas", 40.71, -74.01),
    (14, "UKRAINE HITS THREE RUSSIAN OIL SITES",
     "Overnight strikes hit Novoshakhtinsk refinery, Samara LPDS and Nurlino pump station.",
     "NOVOSHAKHTINSK", "Europe", 47.77, 39.91),
    (15, "RUSSIA TO JAIL STRIKE REPORTERS",
     "Draft laws would jail reporting on Ukrainian strikes for up to five years.",
     "MOSCOW", "Europe", 55.76, 37.62),
    (16, "ITALY AND UKRAINE CLASH OVER LIBYA",
     "Meloni confronts Zelenskyy over a strike on Benghazi.",
     "ROME", "Europe", 41.90, 12.50),
    (17, "ZELENSKYY WARNS OF NEW MASS STRIKE",
     "Russia preparing a new mass strike on energy infrastructure, 30 Nov\u20136 Dec, Kyiv says.",
     "KYIV", "Europe", 50.45, 30.52),
    (18, "RUSSIA LOSES 15,031 TROOPS IN A WEEK",
     "Ukraine\u2019s General Staff: 2,479 lost in a day; cumulative losses ~1,653,465.",
     "KYIV", "Europe", 50.45, 30.52),
    (19, "UKRAINE ORDERS \u20ac450M SAAB RADARS",
     "Kyiv orders Giraffe 1X air-defence radars for 2027.",
     "STOCKHOLM", "Europe", 59.33, 18.07),
    (20, "US REPELS SUSPECTED IRANIAN DRONES",
     "US forces repel six suspected Iranian drones at RAF Lakenheath.",
     "LAKENHEATH", "Europe", 52.41, 0.55),
    (21, "IRAN \u2018USED STARLINK\u2019 IN US ATTACKS",
     "Tehran reportedly used Starlink in attacks on US forces; Musk \u2018enraged\u2019, the Washington Post reports.",
     "TEHRAN", "Middle East", 35.69, 51.39),
    (22, "EIGHT STATES URGE PALESTINE VOTE",
     "Eight European countries call on the Palestinian Authority to hold elections.",
     "BRUSSELS", "Europe", 50.85, 4.35),
    (23, "UN CHIEF: PALESTINIANS\u2019 RIGHT TO SELF-RULE",
     "Guterres says Palestinians have the right to self-determination.",
     "NEW YORK", "Americas", 40.71, -74.01),
    (24, "GAZA DEATH TOLL REACHES 74,746",
     "Gaza death toll since October 2023 hits 74,746; one dies of wounds in Khan Younis.",
     "GAZA CITY", "Middle East", 31.50, 34.47),
    (25, "PRO-PALESTINE MARCHES IN TWO CITIES",
     "Pro-Palestinian protests in Manchester and Stockholm.",
     "MANCHESTER", "Europe", 53.48, -2.24),
    (26, "PIRATES SEIZE CARGO SHIP OFF YEMEN",
     "Six armed men seize the MV Marsa Virgo in the Gulf of Aden; crew safe after pirates leave.",
     "BALHAF", "Middle East", 13.98, 48.18),
    (27, "ALGERIA COUNTS LOCAL VOTES",
     "Voting ends in Algeria\u2019s local elections; tallying starts.",
     "ALGIERS", "Africa", 36.75, 3.06),
    (28, "TWO MIGRANTS DIE, 400+ RESCUED OFF GREECE",
     "Two migrants die and more than 400 are rescued off the Greek coast in a day.",
     "ATHENS", "Europe", 37.98, 23.73),
    (29, "EIGHT HURT IN TIRANA CLASHES",
     "Eight injured and three arrested in clashes in Tirana.",
     "TIRANA", "Europe", 41.33, 19.82),
    (30, "BAHRAIN SUMMONS LEBANON ENVOY",
     "Bahrain summons Lebanon\u2019s ambassador in a diplomatic protest.",
     "MANAMA", "Middle East", 26.23, 50.59),
    (31, "GAZPROM AND BOTAS EXTEND GAS DEAL",
     "Gazprom and Botas extend their gas deal for three years.",
     "ISTANBUL", "Middle East", 41.01, 28.98),
    (32, "COSTA RICA BARS UN RAPPORTEUR",
     "Costa Rica bars the UN special rapporteur on Palestine.",
     "SAN JOS\u00c9", "Americas", 9.93, -84.09),
    (33, "OPEC MEETS AS IRAQ SEEKS MORE",
     "OPEC meets Sunday; Iraq asks for a higher production limit.",
     "VIENNA", "Europe", 48.21, 16.37),
    (34, "PAKISTAN TO STATION TROOPS IN SAUDI",
     "Pakistan announces it will station troops in Saudi Arabia.",
     "ISLAMABAD", "South Asia", 33.68, 73.05),
    (35, "KIM \u2018LIKELY\u2019 TO VISIT CHINA",
     "Kim Jong Un likely to visit China for an early-December summit, sources say.",
     "BEIJING", "East Asia", 39.90, 116.41),
    (36, "KIM CROSSES TO DANDONG",
     "Kim arrives in Dandong via the new Yalu River Bridge; expected to meet Premier Li Qiang.",
     "DANDONG", "East Asia", 40.12, 124.35),
    (37, "PHILIPPINES CHALLENGES CHINESE SHIP",
     "Manila challenges a Chinese vessel over an \u2018illegal\u2019 survey off a northern province.",
     "MANILA", "SE Asia", 14.60, 120.98),
    (38, "AUSTRALIA CONSERVATIVES WIN VICTORIA",
     "Liberal-National Coalition wins Victoria state; Jess Wilson to become premier.",
     "MELBOURNE", "Oceania", -37.81, 144.96),
    (39, "DUTERTE FACES ICC OVER DRUG WAR",
     "Duterte faces ICC proceedings over drug-war murders.",
     "THE HAGUE", "Europe", 52.08, 4.31),
    (40, "APPLE AND OPENAI TRADE THEFT CLAIMS",
     "Apple and OpenAI accuse each other of trade secret theft.",
     "CUPERTINO", "Americas", 37.32, -122.03),
]

UTC_ITEMS = [
    ("02:23", "BEIJING \u2014 China says reunification cannot be stopped"),
    ("05:53", "WASHINGTON \u2014 Trump golfs, blames \u2018act of God\u2019"),
    ("06:30", "MOSCOW \u2014 Russia says 1,017 drones downed"),
    ("07:52", "RIYADH \u2014 Coalition says three Houthi missiles downed"),
    ("08:00", "MADRID \u2014 Spain polls open"),
    ("09:17", "KUNAR \u2014 Blast at school kills seven"),
]

STATS = [
    ("1,017", "DRONES DOWNED"),
    ("3m", "RIAL PER DOLLAR"),
    ("6.7", "QUAKE MAGNITUDE"),
    ("74,746", "GAZA DEATH TOLL"),
    ("15,031", "RUSSIAN TROOPS LOST IN A WEEK"),
    ("100th", "MACY\u2019S PARADE"),
]

REGION_BAR = ("EUROPE 17 \u00b7 MIDDLE EAST 9 \u00b7 AMERICAS 5 \u00b7 EAST ASIA 4 \u00b7 "
              "SOUTH ASIA 2 \u00b7 AFRICA 1 \u00b7 SE ASIA 1 \u00b7 OCEANIA 1")

SUBTITLE = ("Russia downs 1,017 drones \u00b7 Spain votes \u00b7 "
            "Netanyahu offers rival first turn as PM")

DATE_CHECK = ("News to 10:30 UTC, Sunday 29 November 2026. The UTC day is NOT complete "
              "\u2014 stories after this cut-off are not in this paper. A few events reported "
              "today happened late on 28 November UTC (the Kamchatka quake, 13:15 UTC; the "
              "Marsa Virgo seizure, 06:30 UTC; the Riyadh missile alerts, ~23:30 UTC); they "
              "are dated by when they were reported.")

FOOTER = ("Every story was checked against live reporting on 29 November 2026. No story "
          "was copied from the 27 November paper unless it developed further today. Times "
          "in THE DAY IN UTC are as reported. This paper was built the same day, before "
          "the UTC day ended.")

# Pin offsets (dx, dy in map px) where cities coincide or crowd together.
PIN_OFFSETS = {
    1: (-14, -6), 15: (14, -8), 17: (-14, 8), 18: (0, 14),
    9: (10, 10), 14: (16, 2),
    3: (24, -14), 8: (-14, 2), 24: (10, 16),
    5: (-6, -12), 21: (6, 14),
    4: (-16, 4), 30: (16, 2), 26: (0, 0),
    7: (-10, -8), 34: (10, 6),
    20: (10, 10), 25: (-12, -8), 39: (12, -10), 22: (-10, 10),
    16: (-8, 8), 33: (10, -6), 28: (-8, 10), 29: (0, 0),
    27: (-12, 10), 2: (0, 0),
    35: (-10, 6), 36: (10, -6),
    13: (0, -10), 23: (0, 10), 10: (-12, 6),
}

# Rough continent outlines (lon, lat), hand-drawn for a small equirect map.
LAND_POLYS = [
    [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60), (-135, 57),
     (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24),
     (-105, 20), (-97, 16), (-94, 17), (-90, 14), (-83, 9), (-79, 9),
     (-81, 13), (-84, 16), (-87, 21), (-90, 21), (-91, 19), (-97, 26),
     (-93, 30), (-89, 30), (-84, 30), (-81, 25), (-80, 32), (-76, 35),
     (-74, 40), (-70, 42), (-68, 45), (-65, 44), (-60, 47), (-55, 47),
     (-60, 52), (-64, 58), (-68, 58), (-72, 62), (-78, 62), (-85, 66),
     (-92, 66), (-95, 69), (-110, 68), (-125, 70), (-140, 70), (-155, 71),
     (-165, 68)],
    [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68), (-22, 70),
     (-20, 74), (-25, 76), (-35, 77), (-50, 76), (-58, 74), (-60, 70)],
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50), (-70, -54),
     (-66, -55), (-68, -50), (-65, -45), (-62, -41), (-58, -35), (-52, -32),
     (-48, -28), (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3),
     (-44, -2), (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11),
     (-72, 12), (-75, 11)],
    [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
     (-13, 8), (-8, 5), (-4, 5), (0, 6), (6, 4), (9, 4), (9, -1),
     (12, -5), (13, -10), (12, -17), (14, -22), (16, -28), (19, -34),
     (26, -34), (32, -29), (35, -24), (40, -16), (40, -10), (42, -4),
     (46, -1), (51, 2), (51, 10), (48, 11), (43, 12), (40, 15), (38, 18),
     (37, 22), (34, 27), (32, 31), (30, 31), (25, 32), (20, 32),
     (15, 32), (10, 34), (10, 37), (5, 37), (0, 36)],
    [(44, -16), (47, -15), (50, -16), (50, -20), (47, -25), (44, -25),
     (43, -21)],
    [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 49),
     (0, 50), (2, 51), (4, 53), (8, 55), (8, 57), (10, 59), (5, 60),
     (5, 62), (10, 64), (12, 66), (18, 69), (25, 71), (30, 70), (32, 68),
     (35, 66), (40, 68), (44, 68), (50, 69), (55, 68), (60, 69), (66, 69),
     (72, 72), (75, 72), (80, 73), (85, 74), (95, 76), (105, 77),
     (110, 74), (115, 73), (120, 72), (130, 72), (140, 72), (150, 70),
     (158, 69), (162, 66), (170, 67), (178, 65), (178, 62), (170, 60),
     (162, 60), (158, 52), (156, 51), (150, 59), (142, 54), (141, 50),
     (140, 46), (138, 43), (135, 43), (132, 43), (128, 38), (126, 35),
     (122, 38), (120, 35), (122, 32), (120, 28), (118, 25), (110, 21),
     (108, 18), (105, 10), (103, 8), (100, 8), (98, 10), (94, 16),
     (92, 21), (89, 22), (86, 20), (83, 18), (80, 15), (77, 8), (75, 12),
     (72, 20), (68, 23), (66, 25), (62, 25), (58, 26), (56, 27), (52, 28),
     (50, 29), (48, 30), (50, 26), (52, 25), (54, 24), (56, 26), (58, 24),
     (60, 25), (57, 22), (55, 17), (52, 15), (48, 14), (44, 13), (42, 15),
     (39, 21), (38, 24), (36, 28), (35, 29), (34, 31), (36, 36), (33, 36),
     (30, 36), (27, 37), (26, 38), (23, 36), (22, 37), (19, 40), (19, 42),
     (23, 40), (26, 40), (28, 41), (28, 45), (30, 46), (29, 45), (24, 44),
     (22, 44), (19, 45), (18, 44), (15, 44), (12, 44), (10, 44), (8, 44),
     (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 37)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (141, 39),
     (141, 41), (143, 42), (145, 44), (143, 44), (141, 43), (140, 40),
     (139, 38), (137, 36), (135, 33), (132, 31)],
    [(95, 5), (100, 0), (104, -3), (106, -6), (103, -5), (100, 0)],
    [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (113, -4),
     (110, -2)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -8), (147, -9),
     (143, -8), (138, -7), (134, -4)],
    [(113, -22), (114, -30), (115, -33), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -22), (146, -19), (142, -15), (142, -11),
     (140, -17), (136, -15), (135, -12), (132, -12), (130, -13), (126, -14),
     (122, -17), (118, -20)],
    [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38), (178, -37),
     (175, -40), (172, -43), (168, -46)],
]


# ---------------------------------------------------------------- pictures

GOLDPIC = (201, 168, 106)
WHITEPIC = (240, 238, 230)
REDPIC = (200, 80, 60)
GREENPIC = (110, 170, 110)
BLUEPIC = (140, 180, 220)


def _burst(cv, cx, cy, r, rgb):
    for a in range(0, 360, 30):
        rad = math.radians(a)
        cv.line(cx, cy, int(cx + r * math.cos(rad)), int(cy + r * math.sin(rad)), rgb)


def _drone(cv, cx, cy, s, rgb):
    cv.fill_rect(cx - s, cy - 1, 2 * s + 1, 3, rgb)
    cv.fill_rect(cx - 1, cy - s, 3, 2 * s + 1, rgb)
    cv.fill_rect(cx - s - 2, cy - s - 1, 5, 2, rgb)
    cv.fill_rect(cx + s - 2, cy - s - 1, 5, 2, rgb)
    cv.fill_rect(cx - s - 2, cy + s - 1, 5, 2, rgb)
    cv.fill_rect(cx + s - 2, cy + s - 1, 5, 2, rgb)


def draw_picture(cv, n, x, y, w, h):
    cv.fill_rect(x, y, w, h, NAVY)
    cx = x + w // 2
    cy = y + h // 2
    if n == 1:  # drone swarm over a skyline
        for bx in range(x + 4, x + w - 4, 9):
            bh = 4 + ((bx * 7) % 9)
            cv.fill_rect(bx, y + h - bh, 6, bh, (16, 26, 48))
        _drone(cv, cx - w // 4, y + 8, 4, WHITEPIC)
        _drone(cv, cx + w // 6, y + 12, 3, WHITEPIC)
        _drone(cv, cx + w // 3, y + 7, 4, GOLDPIC)
        _burst(cv, cx - w // 5, y + 16, 6, GOLDPIC)
        _burst(cv, cx + w // 4, y + 20, 5, REDPIC)
    elif n == 2:  # ballot box and voting queue
        cv.fill_rect(cx - 14, y + h - 16, 28, 14, GOLDPIC)
        cv.fill_rect(cx - 14, y + h - 18, 28, 3, WHITEPIC)
        cv.fill_rect(cx - 6, y + h - 18, 12, 2, INK)
        cv.fill_rect(cx + 2, y + 6, 5, 9, WHITEPIC)
        cv.line(cx + 4, y + 6, cx + 4, y + h - 18, WHITEPIC)
        for i, qx in enumerate((x + 8, x + 16, x + 24)):
            cv.circle(qx, y + h - 6 - (i % 2) * 3, 2, WHITEPIC)
    elif n == 3:  # handshake before the Knesset
        for i in range(4):
            bx = cx - 18 + i * 10
            cv.fill_rect(bx, y + 4, 3, 12, WHITEPIC)
        cv.fill_rect(cx - 22, y + 2, 44, 3, WHITEPIC)
        cv.fill_rect(cx - 22, y + 16, 44, 2, WHITEPIC)
        cv.fill_rect(cx - 20, cy - 2, 18, 6, GOLDPIC)
        cv.fill_rect(cx + 2, cy - 2, 18, 6, WHITEPIC)
        cv.circle(cx - 2, cy + 1, 4, GOLDPIC)
        cv.circle(cx + 2, cy + 1, 4, WHITEPIC)
    elif n == 4:  # missile intercept in the night sky
        cv.line(x + 6, y + h - 6, cx - 8, y + 8, WHITEPIC)
        cv.line(x + w - 6, y + h - 6, cx + 8, y + 8, WHITEPIC)
        cv.circle(cx - 8, y + 8, 2, WHITEPIC)
        cv.circle(cx + 8, y + 8, 2, WHITEPIC)
        _burst(cv, cx, y + 12, 9, GOLDPIC)
        _burst(cv, cx, y + 12, 5, REDPIC)
        cv.fill_rect(x + 4, y + h - 4, w - 8, 2, (16, 26, 48))
    elif n == 5:  # falling currency chart
        cv.hline(x + 6, y + h - 8, w - 12, WHITEPIC)
        cv.vline(x + 6, y + 6, h - 14, WHITEPIC)
        pts = [(x + 8, y + 8), (x + w // 3, y + 12), (x + w // 2, y + 18),
               (x + 2 * w // 3, y + 22), (x + w - 10, y + h - 12)]
        for i in range(len(pts) - 1):
            cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], REDPIC)
        cv.line(x + w - 14, y + h - 14, x + w - 10, y + h - 12, REDPIC)
        cv.line(x + w - 10, y + h - 12, x + w - 14, y + h - 9, REDPIC)
        cv.circle(x + w - 12, y + 8, 5, GOLDPIC)
    elif n == 6:  # ballot and Taiwan map
        cv.fill_rect(cx - 16, y + h - 15, 26, 13, GOLDPIC)
        cv.fill_rect(cx - 16, y + h - 17, 26, 3, WHITEPIC)
        cv.fill_rect(cx + 14, y + 6, 8, 12, WHITEPIC)
        cv.line(cx + 18, y + 6, cx + 18, y + h - 17, WHITEPIC)
        isl = [(x + w - 26, y + 8), (x + w - 20, y + 6), (x + w - 16, y + 12),
               (x + w - 18, y + 20), (x + w - 24, y + 18)]
        cv.fill_poly(isl, GREENPIC)
    elif n == 7:  # school building and ambulance
        cv.fill_rect(cx - 20, y + 10, 30, h - 16, WHITEPIC)
        cv.fill_poly([(cx - 22, y + 10), (cx - 5, y + 2), (cx + 12, y + 10)], REDPIC)
        for wx in (cx - 16, cx - 8, cx, cx + 4):
            cv.fill_rect(wx, y + 16, 4, 5, NAVY)
        cv.fill_rect(cx + 12, y + h - 12, 22, 9, WHITEPIC)
        cv.fill_rect(cx + 16, y + h - 9, 3, 3, REDPIC)
        cv.fill_rect(cx + 15, y + h - 10, 5, 1, REDPIC)
        cv.circle(cx + 16, y + h - 2, 2, INK)
        cv.circle(cx + 30, y + h - 2, 2, INK)
    elif n == 8:  # aid worker with a clinic cross
        cv.circle(cx, y + 9, 5, WHITEPIC)
        cv.fill_rect(cx - 6, y + 15, 12, h - 18, WHITEPIC)
        cv.fill_rect(cx + 12, y + 6, 12, 12, REDPIC)
        cv.fill_rect(cx + 16, y + 8, 4, 8, WHITEPIC)
        cv.fill_rect(cx + 14, y + 10, 8, 4, WHITEPIC)
        cv.fill_rect(x + 4, y + h - 3, w - 8, 2, GOLDPIC)
    elif n == 9:  # rescue workers at a damaged building
        cv.fill_rect(cx - 20, y + 6, 16, h - 10, (90, 90, 92))
        cv.fill_rect(cx - 2, y + 12, 14, h - 16, (120, 118, 112))
        cv.line(cx - 20, y + 6, cx - 4, y + 14, INK)
        cv.circle(cx + 2, y + h - 12, 4, GOLDPIC)
        cv.fill_rect(cx - 2, y + h - 8, 8, 6, GOLDPIC)
        cv.circle(cx + 14, y + h - 12, 4, WHITEPIC)
        cv.fill_rect(cx + 10, y + h - 8, 8, 6, WHITEPIC)
    elif n == 10:  # golf flag on a green
        cv.fill_rect(x + 4, y + h - 8, w - 8, 6, GREENPIC)
        cv.vline(cx, y + 6, h - 12, WHITEPIC)
        cv.fill_poly([(cx, y + 6), (cx + 12, y + 10), (cx, y + 14)], REDPIC)
        cv.circle(cx - 12, y + h - 10, 2, WHITEPIC)
        cv.circle(cx + 14, y + h - 11, 2, WHITEPIC)
    elif n == 11:  # seismograph trace and mountains
        cv.fill_poly([(x + 4, y + h - 4), (x + w // 3, y + h - 18),
                      (x + w // 2, y + h - 4), (x + 2 * w // 3, y + h - 22),
                      (x + w - 4, y + h - 4)], (90, 90, 92))
        pts = [(x + 4, cy), (x + w // 4, cy - 3), (x + w // 3, cy + 6),
               (x + w // 2, cy - 8), (x + 2 * w // 3, cy + 4),
               (x + 3 * w // 4, cy - 2), (x + w - 4, cy)]
        for i in range(len(pts) - 1):
            cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], REDPIC)
    elif n == 12:  # Eiffel Tower and a falling chart
        cv.line(cx - 10, y + h - 4, cx, y + 4, WHITEPIC)
        cv.line(cx + 10, y + h - 4, cx, y + 4, WHITEPIC)
        cv.hline(cx - 7, y + h - 12, 14, WHITEPIC)
        cv.hline(cx - 4, y + h - 20, 8, WHITEPIC)
        cv.vline(cx, y + 4, 5, WHITEPIC)
        cv.line(x + w - 24, y + 8, x + w - 16, y + 14, REDPIC)
        cv.line(x + w - 16, y + 14, x + w - 8, y + 20, REDPIC)
    elif n == 13:  # parade balloons and marching band
        cv.circle(cx - 12, y + 9, 6, REDPIC)
        cv.circle(cx + 6, y + 8, 6, GOLDPIC)
        cv.circle(cx + 18, y + 10, 5, BLUEPIC)
        cv.line(cx - 12, y + 15, cx - 10, y + h - 8, WHITEPIC)
        cv.line(cx + 6, y + 14, cx + 8, y + h - 8, WHITEPIC)
        for i in range(5):
            cv.circle(x + 8 + i * 8, y + h - 6, 2, WHITEPIC)


# ---------------------------------------------------------------- layout

def draw_card(cv, st, x, y, w, h, big):
    n, headline, standfirst, city, region, _lat, _lon = st
    rc = REGION_COLORS[region]
    cv.rect(x, y, w, h, INK)
    head_h = 16 if big else 13
    cv.fill_rect(x + 1, y + 1, w - 2, head_h, rc)
    label = "%d \u00b7 %s \u00b7 %s" % (n, city, region.upper())
    if text_width(font("LB11"), label, 1) > w - 12:
        label = "%d \u00b7 %s" % (n, city)
    if text_width(font("LB11"), label, 1) > w - 12:
        label = "%d \u00b7 %s" % (n, city.split("-")[0])
    audit("card %d header width" % n, w - 12,
          text_width(font("LB11"), label, 1))
    draw_text(cv, font("LB11"), x + 6, y + head_h - 3, label, WHITE, tracking=1)
    pic_h = 36 if big else 22
    pic_y = y + head_h + 1
    draw_picture(cv, n, x + 1, pic_y, w - 2, pic_h)
    inner = w - 12
    ix = x + 6
    if big:
        hf, hl_lead, sf, sf_lead = font("PF24"), 28, font("LS11"), 14
        top = pic_y + pic_h + 4
    else:
        hf, hl_lead, sf, sf_lead = font("PF16"), 18, font("LS9"), 12
        top = pic_y + pic_h + 3
    hl_lines = wrap(hf, headline, inner)
    base = top + hf["size"]
    for i, ln in enumerate(hl_lines):
        draw_text(cv, hf, ix, base + i * hl_lead, ln, INK)
    sf_top = top + len(hl_lines) * hl_lead + (4 if big else 3)
    sf_lines = wrap(sf, standfirst, inner)
    for i, ln in enumerate(sf_lines):
        draw_text(cv, sf, ix, sf_top + sf["size"] + i * sf_lead, ln, SOFT)
    used = (sf_top + sf["size"] + (len(sf_lines) - 1) * sf_lead + 3) - y
    audit("card %d headline lines" % n, 2 if big else 3, len(hl_lines))
    audit("card %d standfirst lines" % n, 2 if big else 3, len(sf_lines))
    audit("card %d height" % n, h - 1, used)


def build():
    global FONTS
    FONTS = _load_fonts()
    FONTS["PF24"] = _derive(FONTS["PF48"], 2)
    FONTS["PF16"] = _derive(FONTS["PF48"], 3)
    cv = Canvas()

    # top bar
    cv.fill_rect(0, 0, W, 15, INK)
    draw_text(cv, font("LB11"), 8, 11, "THE WORLD IN ONE DAY", WHITE, tracking=2)
    draw_text(cv, font("LB11"), 8, 11, "40 STORIES FROM ONE DAY", WHITE,
              tracking=2, align="right", width=W - 16)

    # masthead
    draw_text(cv, font("PF48"), 0, 76, "SUNDAY 29 NOVEMBER 2026", INK,
              align="center", width=W)
    audit("masthead width", W - 16, text_width(font("PF48"), "SUNDAY 29 NOVEMBER 2026"))
    draw_text(cv, font("LS11"), 0, 96, SUBTITLE, SOFT, align="center", width=W)
    audit("subtitle width", W - 16, text_width(font("LS11"), SUBTITLE))
    cv.fill_rect(8, 103, W - 16, 2, GOLD)
    cv.hline(8, 106, W - 16, INK)

    # the day in UTC
    utc_y, utc_h = 110, 36
    cv.fill_rect(8, utc_y, 96, utc_h, INK)
    draw_text(cv, font("LB11"), 8, utc_y + 14, "THE DAY", WHITE,
              align="center", width=96)
    draw_text(cv, font("LB11"), 8, utc_y + 27, "IN UTC", WHITE,
              align="center", width=96)
    col_w = 151
    for i, (t, txt) in enumerate(UTC_ITEMS):
        cx0 = 110 + i * col_w
        draw_text(cv, font("LB11"), cx0, utc_y + 12, t, RED, tracking=1)
        lines = wrap(font("LS10"), txt, 150)
        audit("utc %d lines" % i, 2, len(lines))
        for j, ln in enumerate(lines):
            draw_text(cv, font("LS10"), cx0, utc_y + 24 + j * 12, ln, INK)

    # stat boxes
    st_y, st_h = 150, 50
    box_w = 163
    for i, (val, lab) in enumerate(STATS):
        bx = 8 + i * (box_w + 6)
        cv.rect(bx, st_y, box_w, st_h, INK)
        draw_text(cv, font("LB20"), bx, st_y + 22, val, INK,
                  align="center", width=box_w)
        lab_lines = wrap(font("LB11"), lab, box_w - 12, tracking=1)
        audit("stat %d label lines" % i, 2, len(lab_lines))
        for j, ln in enumerate(lab_lines):
            draw_text(cv, font("LB11"), bx, st_y + 35 + j * 12, ln, SOFT,
                      tracking=1, align="center", width=box_w)

    # region bar
    draw_text(cv, font("LB11"), 0, 214, REGION_BAR, INK, tracking=1,
              align="center", width=W)
    audit("region bar width", W - 16, text_width(font("LB11"), REGION_BAR, 1))

    # highlight cards: 3 big, then 5 + 5 small
    rows = [(STORIES[0:3], 220, 146, 332, True),
            (STORIES[3:8], 370, 134, 196, False),
            (STORIES[8:13], 508, 132, 196, False)]
    for group, ry, rh, cw, big in rows:
        gap = 6 if big else 7
        for i, st in enumerate(group):
            draw_card(cv, st, 8 + i * (cw + gap), ry, cw, rh, big)

    # map + also on
    draw_text(cv, font("LB11"), 8, 654, "WHERE IT HAPPENED", INK, tracking=1)
    draw_text(cv, font("LB11"), 8, 654, "PINS 1\u201340 \u00b7 COLOUR = REGION", SOFT,
              tracking=1, align="right", width=W - 16)
    map_x, map_y, map_w, map_h = 8, 678, 450, 225
    cv.fill_rect(map_x, map_y, map_w, map_h, SEA)
    cv.rect(map_x, map_y, map_w, map_h, INK)
    lat_top, lat_bot = 84.0, -58.0

    def mx(lon):
        return map_x + int((lon + 180.0) / 360.0 * map_w)

    def my(lat):
        return map_y + int((lat_top - lat) / (lat_top - lat_bot) * map_h)

    for poly in LAND_POLYS:
        pts = [(mx(lon), my(lat)) for lon, lat in poly]
        cv.fill_poly(pts, LAND)
    for poly in LAND_POLYS:
        pts = [(mx(lon), my(lat)) for lon, lat in poly]
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            cv.line(x1, y1, x2, y2, LAND_EDGE)
    # pins
    for (n, _hl, _sf, _city, region, lat, lon) in STORIES:
        bx, by = mx(lon), my(lat)
        dx, dy = PIN_OFFSETS.get(n, (0, 0))
        cx, cy = bx + dx, by + dy
        if (dx, dy) != (0, 0):
            cv.line(cx, cy, bx, by, FAINT)
        cv.ring(cx, cy, 7, WHITE)
        cv.circle(cx, cy, 6, REGION_COLORS[region])
        num = str(n)
        nw = text_width(font("LB9"), num)
        draw_text(cv, font("LB9"), cx - nw / 2.0, cy + 3, num, WHITE)
    draw_text(cv, font("LB11"), map_x, 940,
              "40 STORIES \u00b7 8 REGIONS \u00b7 EVERY PIN NUMBERED", FAINT, tracking=1)

    # also on
    ao_x = 466
    ao_w = W - 8 - ao_x
    col_w = (ao_w - 8) // 2
    draw_text(cv, font("LB11"), ao_x, 672,
              "ALSO ON SUNDAY 29 NOVEMBER 2026 \u2014 27 MORE", INK, tracking=1)
    audit("also-on header width", ao_w,
          text_width(font("LB11"), "ALSO ON SUNDAY 29 NOVEMBER 2026 \u2014 27 MORE", 1))
    row_h = 20.5
    for k, st in enumerate(STORIES[13:]):
        n, headline, standfirst, city, region, _lat, _lon = st
        col = k // 14
        row = k % 14
        x0 = ao_x + col * (col_w + 8)
        y0 = 678 + row * row_h
        num = str(n)
        nw = text_width(font("LB9"), num)
        draw_text(cv, font("LB9"), x0, y0 + 9, num, REGION_COLORS[region])
        hl = headline
        audit("also %d headline width" % n, col_w - nw - 4,
              text_width(font("LS9"), hl))
        draw_text(cv, font("LS9"), x0 + nw + 4, y0 + 9, hl, INK)
        tail = " \u2014 " + city
        avail = col_w - text_width(font("LS9"), tail)
        sf = truncate(font("LS9"), standfirst, avail)
        draw_text(cv, font("LS9"), x0, y0 + 19, sf + tail, SOFT)
        audit("also %d standfirst width" % n, col_w,
              text_width(font("LS9"), sf + tail))

    # date check
    dc_y = 972
    cv.fill_rect(8, dc_y, 100, 26, RED)
    draw_text(cv, font("LB11"), 8, dc_y + 17, "DATE CHECK", WHITE,
              align="center", width=100)
    dc_lines = wrap(font("LS10"), DATE_CHECK, W - 8 - 116)
    audit("date check lines", 2, len(dc_lines))
    for j, ln in enumerate(dc_lines):
        draw_text(cv, font("LS10"), 116, dc_y + 10 + j * 12, ln, INK)

    # footer
    ft_y = 1002
    draw_text(cv, font("LB11"), 8, ft_y + 9, "HOW WE CHECKED", INK, tracking=1)
    ft_lines = wrap(font("LS9"), FOOTER, W - 8 - 140)
    audit("footer lines", 2, len(ft_lines))
    for j, ln in enumerate(ft_lines):
        draw_text(cv, font("LS9"), 140, ft_y + 9 + j * 11, ln, SOFT)

    return cv


# ---------------------------------------------------------------- png

def write_png(path, cv):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    cv = build()
    bad = [(name, a, u) for name, a, u in AUDIT if u > a]
    for name, allowed, used in AUDIT:
        print("AUDIT %-28s allowed=%s used=%s %s" % (
            name, allowed, used, "OK" if used <= allowed else "OVERFLOW"),
            file=sys.stderr)
    if bad:
        print("AUDIT FAILED: %d overflowing boxes" % len(bad), file=sys.stderr)
        sys.exit(3)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(path, cv)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
