import numpy as np
cameras = {
    '23-140806-005': {
        "dims": (800,600),
        "matrix": np.array([
            [ 5459.75888284, 0.0, 397.551091093],
            [ 0.0, 3318.84718068, 299.88428802],
            [ 0.0, 0.0, 1.0],
        ],dtype=np.float32).reshape(3,3),
        "distortion": np.array([ -0.0733110722706, -1018.84505861, -0.0797856461603, 0.162795675362, 1911.70027156, -0.00392852634946, -1163.50035729, -2107.20172722],dtype=np.float32),
    },
    '23-141118-006': {
        "dims": (800,600),
        "matrix": np.array([
            [ 4468.04866995, 0.0, 373.49238727],
            [ 0.0, 4377.36229049, 314.732577836],
            [ 0.0, 0.0, 1.0],
        ],dtype=np.float32).reshape(3,3),
        "distortion": np.array([ -1.26304127786, 15.7308486852, -0.0710371101016, -0.0280526261816, 4943.21283602, 3.56565409336, -98.5623885645, -4983.60243093],dtype=np.float32),
    },
}

import cv2
for k in cameras:
    c = cameras[k]
    (c['dist_map1'],c['dist_map2'])= cv2.initUndistortRectifyMap(c['matrix'],c['distortion'],None,c['matrix'],c['dims'],cv2.CV_32F)
