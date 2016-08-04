import numpy as np
cameras = {
    '23-141118-006': {
        "dims": (800,600),
        "matrix": np.array([
            [ 3047.88905243, 0.0, 399.011250342],
            [ 0.0, 2086.83461666, 299.792543612],
            [ 0.0, 0.0, 1.0],
        ],dtype=np.float32).reshape(3,3),
        "distortion": np.array([ 0.0721889744766, -69.8251108116, -0.0104149231594, -0.079590520964, -4847.84056902, -0.0593445405784, -67.4452255186, -5118.14037972],dtype=np.float32),
    },
}

import cv2
for k in cameras:
    c = cameras[k]
    (c['dist_map1'],c['dist_map2'])= cv2.initUndistortRectifyMap(c['matrix'],c['distortion'],None,c['matrix'],c['dims'],cv2.CV_32F)
