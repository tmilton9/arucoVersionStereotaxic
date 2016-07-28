import numpy as np


circles_wide = 8
circles_tall = 12
circle_spacing = 5.
radius = 1.5

circle_points=np.zeros((circles_wide*circles_tall,3),np.float32)
circle_points[:,:2] = np.mgrid[0:circles_wide,0:circles_tall].T.reshape(-1,2)*(circle_spacing,circle_spacing)


with open('circle-grid.svg','w') as f:
    f.write('<?xml version="1.0" standalone="no"?>')
    f.write('<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">')
    f.write('<svg width="20cm" height="27cm" viewBox="0 0 200 270" xmlns="http://www.w3.org/2000/svg" version="1.1">')


    for i in range(0,circles_wide*circles_tall):
        x = i%circles_wide
        y = i/circles_wide
        f.write('<circle cx="'+str(x*circle_spacing+20)+'" cy="'+str(y*circle_spacing+20)+'" r="'+str(radius)+'" fill="black" />\n')


    f.write('</svg>\n')


print(circle_points)

