import numpy as np

board=  [[2,0,1,1,1,0,0,0,0]]
        
board = np.array(board)
print([tuple(pos) for pos in np.argwhere(board == 0)])




