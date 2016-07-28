import numpy as np

feature_width = 10
def check_matches(pat1,pat2):
    matches =0
    match_ident=1
    match_90=1
    match_180=1
    match_270=1
    match_ident_f=1
    match_90_f=1
    match_180_f=1
    match_270_f=1

    for i in range(0,len(pat1)):
        if pat1[i] != pat2[i]:
            match_ident=0
        if pat1[i] != pat2[(len(pat1)-i)%len(pat1)]:
            match_ident_f=0

        if pat1[i] != pat2[(i+2)%8]:
            match_90=0
        if pat1[i] != pat2[((len(pat1)-i-2)%len(pat1))]:
            match_90_f=0

        if pat1[i] != pat2[(i+4)%len(pat1)]:
            match_180=0
        if pat1[i] != pat2[((len(pat1)-i-4)%len(pat1))]:
            match_180_f=0

        if pat1[i] != pat2[(i+6)%8]:
            match_270=0
        if pat1[i] != pat2[((len(pat1)-i-6)%len(pat1))]:
            match_270_f=0



    return match_ident+match_90+match_180+match_270+match_90_f+match_180_f+match_270_f;


def gen_feature_sets(petals):
    patterns =[]
    for v in range(0,2**petals):
        pat = []
        for i in range(0,petals):
            pat = pat+[v%2]
            v=v/2

        matches = 0
        pat_test = patterns+[pat]
        for p in pat_test:
            matches = matches+check_matches(pat,p)

        if matches==1:
            patterns=pat_test



    return patterns


def write_feature(f,x, y,size,pattern):

    f.write('<rect x="'+str(x-50)+'" y="'+str(y-50)+'" width="'+str(size+100)+'" height="'+str(size+100)+'" fill="white" stroke="black" />\n')

    f.write('<rect x="'+str(x)+'" y="'+str(y)+'" width="'+str(size)+'" height="'+str(size)+'" fill="black" />\n')
    pi2 = 2*3.14159252
    center_radius = 0.00*size*0.5;
    inner_radius = 0.3*size*0.5
    outer_radius = 0.65*size*0.5
    free_space = 0.3
    angular_space = pi2*free_space/8
    angular_petal = pi2*(1-free_space)/8
    current_ang = -angular_petal*0.5
    for v in range(0,8):
        if pattern[v]:
            cpx1 = x+np.cos(current_ang)*center_radius+size*0.5
            cpy1 = y+np.sin(current_ang)*center_radius+size*0.5

            cpx2 = x+np.cos(current_ang+angular_petal)*center_radius+size*0.5
            cpy2 = y+np.sin(current_ang+angular_petal)*center_radius+size*0.5



            xp1 = x+np.cos(current_ang)*inner_radius+size*0.5
            yp1 = y+np.sin(current_ang)*inner_radius+size*0.5

            xp2a = x+np.cos(current_ang)*outer_radius+size*0.5
            yp2a = y+np.sin(current_ang)*outer_radius+size*0.5

            xp2b = x+np.cos(current_ang+angular_petal)*outer_radius+size*0.5
            yp2b = y+np.sin(current_ang+angular_petal)*outer_radius+size*0.5

            xp3 = x+np.cos(current_ang+angular_petal)*inner_radius+size*0.5
            yp3 = y+np.sin(current_ang+angular_petal)*inner_radius+size*0.5

            f.write('<path d="M'+str(cpx1)+','+str(cpy1))

            f.write(' L'+str(xp1)+','+str(yp1))
            f.write(' C'+str(xp2a)+','+str(yp2a)+','+str(xp2b)+','+str(yp2b)+','+str(xp3)+','+str(yp3))
            f.write(' L'+str(cpx2)+','+str(cpy2))

            f.write('x" fill="white" stroke="none" stroke-width="0" />\n')

        current_ang=current_ang+angular_petal+angular_space

patterns=gen_feature_sets(8)
print(patterns)
print(len(patterns))

pattern_width=feature_width*10
with open('features.svg','w') as f:
    f.write('<?xml version="1.0" standalone="no"?>')
    f.write('<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">')
    f.write('<svg width="20cm" height="27cm" viewBox="0 0 2000 2700" xmlns="http://www.w3.org/2000/svg" version="1.1">')


    for i in range(0,len(patterns)):
        x = i%6
        y = i/6
        write_feature(f,100+(100+pattern_width)*x,100+(100+pattern_width)*y,pattern_width,patterns[i])
        f.write('<text x="'+str(100+(100+pattern_width)*x)+'" y="'+str(70+(100+pattern_width)*y)+'" fill="black">'+str(i)+'</text>')

    f.write('</svg>\n')

with open('features.py','w') as f:
    f.write('size='+str(feature_width)+'\n')
    f.write('dictionary={\n');

    num=0
    for p in patterns:
        for i in range(0,4):
            f.write(' "')
            for v in range(0,len(p)):
                f.write(str(p[(v+2*i)%8]))
            f.write('" : ['+str(num)+', ('+str(np.sin(-i*np.pi/2))+','+str(np.cos(-i*np.pi/2.))+',0), '+str(90*i)+'],\n')

        num=num+1
    f.write('};\n')




