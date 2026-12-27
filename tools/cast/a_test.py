from kit import *
def corgi():
    s=Cast('biscuit','Biscuit','kimo',.84,'Herds the ball home','#f2a25a','animal')
    O,W_,C='#ef9a4a','#fff6e6','#ffe0b8'
    head=lambda q:smin(smin(ell(q,(0,.01,.245),(.222,.205,.195)),ell(mir(q),(.10,-.055,.13),(.115,.115,.10)),.07),ell(q,(0,-.185,.125),(.082,.105,.066)),.05)
    s.skull=lambda p:head(s.hp(p)); s.facefn=lambda p:ell(s.hp(p),(0,.01,.225),(.235,.225,.215))
    blaze=lambda p:np.maximum((np.abs(s.hp(p)[:,0])-.030-.055*sstep(.24,.06,s.hp(p)[:,2])-.05*sstep(.14,.06,s.hp(p)[:,2])),s.hp(p)[:,1]+.02)
    s.add('head',s.skull,O,FUR,2200,[(blaze,W_,FUR)],part=0)
    s.add('nose',lambda p:ell(s.hp(p),(0,-.287,.150),(.032,.022,.022)),'#2a1c20',DARK,160,h=.004,part=0)
    for S,q in(('L',1),('R',-1)):
        s.chain('ear'+S,'head',[s.h(.125*q,.03,.40),s.h(.165*q,.035,.50)])
        ear=lambda p,q=q:smax(ell((s.hp(p)-A(.145*q,.035,.44))@R('y',-18*q),(0,0,0),(.072,.030,.135)),-ell((s.hp(p)-A(.145*q,.035,.44))@R('y',-18*q),(0,-.045,-.01),(.045,.030,.10)),.01)
        s.add('ear'+S,ear,O,FUR,420,[(lambda p,q=q:np.maximum(ell((s.hp(p)-A(.145*q,-.0,.43))@R('y',-18*q),(0,0,0),(.050,.05,.105)),s.hp(p)[:,1]-.022),'#ffb9a0',FUR)],w=('chain','head','ear'+S,lambda v:(v[:,2]-s.H[2]-.36)/.16),part=0,h=.006)
    body=lambda p:smin(smin(s.torso(p,belly=.02),s.legs(p),.03),s.arms(p),.03)
    s.add('body',lambda p:np.minimum(body(p),s.neck(p,.095)),O,FUR,2200,[(lambda p:np.maximum(p[:,1]+.02,np.abs(p[:,0])-.09),W_,FUR),(lambda p:p[:,2]-.20,W_,FUR),(lambda p: s.cuff(p, s.armlen()-.10),W_,FUR)],w='skin',part=0)
    s.add('hands',lambda p:s.hands(p,.021,1.05,.3),W_,FUR,1500,h=.0055,w='hands',part=0)
    s.add('feet',lambda p:s.paws(p),W_,FUR,800,h=.0062,w='shoe',part=0)
    U=lambda p:np.arctan2(p[:,0],-p[:,1])*8/(2*np.pi);Z=lambda p:(p[:,2]-s.J['hips'][2])*9.5;ar=lambda p:(np.abs((U(p)+.5)%1-.5)*2+np.abs((Z(p)+.5)%1-.5)*2-.86)*.05
    s.add('vest',lambda p:s.top(p,.018,sleeve=0,belly=.02,hem=s.J['hips'][2]-.03),'#2f7d5b',CLOTH,1500,[(ar,'#f6e3b4',CLOTH),(lambda p:p[:,2]-s.J['hips'][2]+.005,'#1f5a42',CLOTH)],w='top')
    s.add('tie',lambda p:np.minimum(ell(mir(p),(.036,-.128,s.J['neck'][2]-.018),(.036,.018,.024)),ell(p,(0,-.136,s.J['neck'][2]-.018),(.014,.016,.015))),'#e5484d',CLOTH,300,h=.005,w='top')
    s.add('cap',lambda p:smin(ell(s.hp(p),(0,.0,.415),(.150,.165,.058)),ell(s.hp(p),(0,-.135,.375),(.105,.085,.020)),.02),'#2f7d5b',CLOTH,700,[(lambda p:np.abs(np.abs(s.hp(p)[:,0])-.055)-.004,'#f6e3b4',CLOTH)])
    s.chain('tail','hips',[(0,.12,s.J['hips'][2]+.03),(0,.20,s.J['hips'][2]+.07)])
    s.add('tail',lambda p:ell(p,(0,.175,s.J['hips'][2]+.06),(.048,.07,.055)),O,FUR,240,[(lambda p:.20-p[:,1],W_,FUR)],w=('chain','hips','tail',lambda v:(v[:,1]-.11)/.14),part=0)
    return s.face(skin='#fff6e6',st=FUR,skintint=FUR,ez=.215,ex=.088,mz=.085,iris=['#2a160c','#7a4420','#d08a3a'],style='dot',opk=.62,base=dict(rx=.036,rz=.047,mw=.034),brow='#ffd9a0',browt=.012,browl=.024,browz=.076,blush=None,)
def granny():
    s=Cast('pearl','Pearl','nalu',.95,'Seventy-four. Still under par.','#b79be8','human',hh=1.0,hw=1.02)
    SK='#f0c4a0';HR='#e9e6f2'
    hd=lambda p:smin(smin(s._skull(p),s.nose_(p),.016),s.ears(p),.01); s.facefn=lambda p:ell(s.hp(p),(0,.02,.225),(.215,.24,.25))
    s.add('head',hd,SK,(.79,.60,.62,.0157),2300,part=0,nrm=lambda p:smin(s.facefn(p),smin(s.nose_(p),s.ears(p),.01),.03))
    s.add('neck',lambda p:s.neck(p,.060),SK,SKIN,200,part=0,w='skin')
    def hair(p):
        q=s.hp(p);d=np.maximum(s._skull(p)-.030,-(q[:,1]+.02+.55*np.maximum(0,.33-q[:,2])));d=np.maximum(d,.02-q[:,2]*1.0)
        front=ell(mir(q),(.085,-.150,.415),(.115,.075,.060),R('y',28));d=smin(d,front,.03)
        for a in range(7): t=a/6*2-1;d=smin(d,ell(q,(t*.17,.02+.10*(1-abs(t)),.44-.08*abs(t)),(.06,.10,.05)),.018)
        d=smin(d,ell(mir(q),(.205,-.02,.27),(.040,.055,.085)),.02)
        return d
    s.add('hair',hair,HR,HAIR,1900,h=.0075)
    s.add('bun',lambda p:smin(torus((s.hp(p)-A(0,.10,.525))@R('x',-20),(0,0,0),.045,.042,'z'),ell(s.hp(p),(0,.105,.545),(.05,.05,.045)),.01),HR,HAIR,520,h=.006)
    s.add('pin',lambda p:rod(s.hp(p),(-.12,.07,.50),(.12,.12,.59),.0075),'#ff7ab0',PLASTIC,90,h=.0045)
    gl=lambda p:(lambda q:np.minimum(torus(q,(.082,s.front(.082,.205)-.026,.200),.066,.0085,'y',1.0),np.minimum(rod(q,(.016,s.front(0,.21)-.030,.212),(-.001,s.front(0,.21)-.031,.215),.006),rod(q,(.148,s.front(.10,.205)-.012,.212),(.215,.0,.225),.006))))(mir(s.hp(p)))
    s.add('glasses',gl,'#d2457a',PLASTIC,900,h=.0042,ink=.7,solid=False)
    CD='#a98be0'
    s.add('cardigan',lambda p:s.top(p,.022,sleeve=.255,hem=s.J['hips'][2]-.035,sr=.004),CD,CLOTH,2200,[(lambda p:np.maximum(np.abs(p[:,0])-.030-.10*sstep(s.J['chest'][2],s.J['neck'][2],p[:,2]),p[:,1]+.02),'#fff6ea',WHITE),(lambda p:np.maximum(np.abs(np.abs(p[:,0])-.036-.10*sstep(s.J['chest'][2],s.J['neck'][2],p[:,2]))-.007,p[:,1]+.02),'#8264c4',CLOTH),(lambda p: s.cuff(p, .235),'#8264c4',CLOTH),(lambda p:p[:,2]-s.J['hips'][2]+.012,'#8264c4',CLOTH)],w='top')
    bead=lambda p:np.min([ell(p,(.082*np.sin(a),-.030-.088*np.cos(a),s.J['neck'][2]-.012-.030*np.cos(a)**2*(np.cos(a)>0)),(.0145,)*3) for a in np.linspace(-1.9,1.9,15)],0)
    s.add('pearls',bead,'#fffaf0',(.8,.78,.95,.9),700,h=.005,w='top',ink=.7)
    s.add('skirt',lambda p:s.skirt(p,s.J['hips'][2]+.02,.245,.128,.225,14,.010),'#5b6fc0',CLOTH,1700,[(lambda p:np.abs(p[:,2]-.285)-.010,'#ffd34a',CLOTH)],w='skirt')
    s.add('legs',lambda p:s.legs(p,(.07,.056,.056,.048)),SK,SKIN,700,w='legs',part=0)
    s.add('forearms',lambda p:s.arms(p),SK,SKIN,300,w='skin',part=0)
    s.add('hands',lambda p:s.hands(p,.018),SK,SKIN,1700,h=.0052,w='hands',part=0)
    s.shoe('#fff6ea','#ff9cc0',lace='#ff7ab0',sock=('#fffdf8',.17))
    return s.face(skin=SK,ez=.205,ex=.080,mz=.078,iris=['#1c3a5c','#3f7fc0','#9ad4ff'],brow='#cfcbe0',browt=.0095,browz=.098,lash=.0095,flick=.012,blush='#ff7f7a')
if __name__=='__main__':
    for f in (corgi,granny): f().build().save()
