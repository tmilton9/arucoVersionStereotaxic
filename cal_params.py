import numpy as np
cameras = {
    '23-141118-006': {
        "dims": (1280,1024),
        "matrix": np.array([
            [ 3332.33781984, 0.0, 637.304717461],
            [ 0.0, 3379.44266183, 510.396813258],
            [ 0.0, 0.0, 1.0],
        ],dtype=np.float32).reshape(3,3),
        "distortion": np.array([ 0.194491739559, -8.1018579493, 0.0210190674804, -0.0074256470511, -548.734559222, -0.186097709751, -14.9282457924, -502.579644847],dtype=np.float32),
    },
    '23-140806-005': {
        "dims": (1280,1024),
        "matrix": np.array([
            [ 3363.01308773, 0.0, 607.625358583],
            [ 0.0, 3351.22668851, 458.667715162],
            [ 0.0, 0.0, 1.0],
        ],dtype=np.float32).reshape(3,3),
        "distortion": np.array([ -0.049626913104, 32.9971969484, -0.0157759886324, -0.015992006258, 181.561623673, -0.421293587541, 34.21970098, 56.1443892918],dtype=np.float32),
    },
}

import cv2
for k in cameras:
    c = cameras[k]
    (c['dist_map1'],c['dist_map2'])= cv2.initUndistortRectifyMap(c['matrix'],c['distortion'],None,c['matrix'],c['dims'],cv2.CV_32F)
