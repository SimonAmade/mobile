def tree(h):
    im=Image.new("RGBA",(22,h+8)); p=im.load(); G=[H("1f5a3a"),H("2e7d47"),H("45a356")]
    for y in range(h):
        layer=(y%7)/7; half=int(2+(y/h)*9*(0.6+0.4*layer))
        for x in range(11-half,11+half+1):
            p[x,y]=(*(G[2] if x<11-half/3 and layer<0.5 else G[1] if x<11+half/2 else G[0]),255)
    for y in range(h,h+6):
        for x in(10,11): p[x,y]=(*H("6a4426"),255)
    return outline(im)
