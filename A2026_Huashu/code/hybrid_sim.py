import numpy as np
import networkx as nx
from numba import njit, prange
import time

@njit(fastmath=True)
def dist_segment_to_segment(p1, q1, p2, q2):
    u = q1 - p1
    v = q2 - p2
    w = p1 - p2
    a = u[0]*u[0] + u[1]*u[1] + u[2]*u[2]
    b = u[0]*v[0] + u[1]*v[1] + u[2]*v[2]
    c = v[0]*v[0] + v[1]*v[1] + v[2]*v[2]
    d = u[0]*w[0] + u[1]*w[1] + u[2]*w[2]
    e = v[0]*w[0] + v[1]*w[1] + v[2]*w[2]
    D = a * c - b * b
    SMALL_NUM = 1e-12

    if D < SMALL_NUM:
        sN = 0.0
        sD = 1.0
        tN = e
        tD = c
    else:
        sN = (b * e - c * d)
        tN = (a * e - b * d)
        sD = D
        tD = D
        if sN < 0.0:
            sN = 0.0
            tN = e
            tD = c
        elif sN > sD:
            sN = sD
            tN = e + b
            tD = c

    if tN < 0.0:
        tN = 0.0
        if -d < 0.0:
            sN = 0.0
        elif -d > a:
            sN = sD
        else:
            sN = -d
            sD = a
    elif tN > tD:
        tN = tD
        if (-d + b) < 0.0:
            sN = 0.0
        elif (-d + b) > a:
            sN = sD
        else:
            sN = (-d + b)
            sD = a

    sc = 0.0 if abs(sN) < SMALL_NUM else sN / sD
    tc = 0.0 if abs(tN) < SMALL_NUM else tN / tD
    dx = w[0] + (sc * u[0]) - (tc * v[0])
    dy = w[1] + (sc * u[1]) - (tc * v[1])
    dz = w[2] + (sc * u[2]) - (tc * v[2])
    return np.sqrt(dx*dx + dy*dy + dz*dz)

@njit(fastmath=True)
def dist_point_to_segment(pt, p1, q1):
    u = q1 - p1
    w = pt - p1
    c1 = u[0]*w[0] + u[1]*w[1] + u[2]*w[2]
    if c1 <= 0:
        return np.sqrt(w[0]*w[0] + w[1]*w[1] + w[2]*w[2])
    c2 = u[0]*u[0] + u[1]*u[1] + u[2]*u[2]
    if c2 <= c1:
        w2_x = pt[0] - q1[0]
        w2_y = pt[1] - q1[1]
        w2_z = pt[2] - q1[2]
        return np.sqrt(w2_x*w2_x + w2_y*w2_y + w2_z*w2_z)
    b = c1 / c2
    pb_x = p1[0] + b * u[0]
    pb_y = p1[1] + b * u[1]
    pb_z = p1[2] + b * u[2]
    dx = pt[0] - pb_x
    dy = pt[1] - pb_y
    dz = pt[2] - pb_z
    return np.sqrt(dx*dx + dy*dy + dz*dz)

@njit(parallel=True, fastmath=True)
def build_hybrid_adj(pieces_s, pieces_e, pieces_cyl_id, N_A,
                     spheres_pos, N_B,
                     thresh_AA, thresh_AB, thresh_BB):
    M_A = len(pieces_s)
    total_nodes = N_A + N_B
    adj = np.zeros((total_nodes, total_nodes), dtype=np.bool_)
    
    # 1. Cylinder - Cylinder (AA)
    for i in prange(M_A):
        c_i = pieces_cyl_id[i]
        p1 = pieces_s[i]
        q1 = pieces_e[i]
        for j in range(i + 1, M_A):
            c_j = pieces_cyl_id[j]
            if c_i == c_j or adj[c_i, c_j]:
                continue
            p2 = pieces_s[j]
            q2 = pieces_e[j]
            d = dist_segment_to_segment(p1, q1, p2, q2)
            if d <= thresh_AA:
                adj[c_i, c_j] = True
                adj[c_j, c_i] = True
                
    # 2. Cylinder - Sphere (AB)
    for i in prange(M_A):
        c_i = pieces_cyl_id[i]
        p1 = pieces_s[i]
        q1 = pieces_e[i]
        for b in range(N_B):
            s_node = N_A + b
            if adj[c_i, s_node]:
                continue
            pt = spheres_pos[b]
            d = dist_point_to_segment(pt, p1, q1)
            if d <= thresh_AB:
                adj[c_i, s_node] = True
                adj[s_node, c_i] = True
                
    # 3. Sphere - Sphere (BB)
    for b1 in prange(N_B):
        s1 = N_A + b1
        pt1 = spheres_pos[b1]
        for b2 in range(b1 + 1, N_B):
            s2 = N_A + b2
            dx = pt1[0] - spheres_pos[b2, 0]
            dy = pt1[1] - spheres_pos[b2, 1]
            dz = pt1[2] - spheres_pos[b2, 2]
            d = np.sqrt(dx*dx + dy*dy + dz*dz)
            if d <= thresh_BB:
                adj[s1, s2] = True
                adj[s2, s1] = True
                
    return adj

def truncate_segment_pbc(p1, p2, L=10000.0):
    half_L = L / 2.0
    t_cuts = [0.0, 1.0]
    v = p2 - p1
    for dim in range(3):
        if abs(v[dim]) > 1e-9:
            min_val = min(p1[dim], p2[dim])
            max_val = max(p1[dim], p2[dim])
            k_min = int(np.floor((min_val - half_L) / L))
            k_max = int(np.ceil((max_val - half_L) / L)) + 1
            for k in range(k_min, k_max + 1):
                plane = k * L + half_L
                if (p1[dim] - plane) * (p2[dim] - plane) < 0:
                    t = (plane - p1[dim]) / v[dim]
                    if 0.0 < t < 1.0:
                        t_cuts.append(t)
    t_cuts = sorted(list(set(t_cuts)))
    pieces = []
    for i in range(len(t_cuts) - 1):
        t_start = t_cuts[i]
        t_end = t_cuts[i+1]
        mid_t = (t_start + t_end) / 2.0
        mid_p = p1 + mid_t * v
        shift = np.zeros(3)
        for dim in range(3):
            n = np.floor((mid_p[dim] + half_L) / L)
            shift[dim] = n * L
        piece_p1 = (p1 + t_start * v) - shift
        piece_p2 = (p1 + t_end * v) - shift
        pieces.append((piece_p1, piece_p2))
    return pieces

def simulate_hybrid_percolation(N_A, N_B, L=10000.0, H_A=5000.0, R_A=30.0, R_B=200.0, gap_thresh=1.8):
    half_L = L / 2.0
    half_H = H_A / 2.0
    total_nodes = N_A + N_B
    
    # 1. Medium A pieces
    pieces_s = []
    pieces_e = []
    pieces_cyl_id = []
    left_nodes = set()
    right_nodes = set()
    
    SURF_LEFT_THRESH_A = -half_L + R_A + gap_thresh
    SURF_RIGHT_THRESH_A = half_L - R_A - gap_thresh
    
    if N_A > 0:
        centers_A = np.random.uniform(-half_L, half_L, size=(N_A, 3))
        cos_theta = np.random.uniform(-1.0, 1.0, size=N_A)
        sin_theta = np.sqrt(np.maximum(0.0, 1.0 - cos_theta**2))
        phi = np.random.uniform(0.0, 2.0 * np.pi, size=N_A)
        dirs = np.column_stack([sin_theta * np.cos(phi), sin_theta * np.sin(phi), cos_theta])
        p1 = centers_A - half_H * dirs
        p2 = centers_A + half_H * dirs
        
        for i in range(N_A):
            pieces = truncate_segment_pbc(p1[i], p2[i], L)
            for s, e in pieces:
                pieces_s.append(s)
                pieces_e.append(e)
                pieces_cyl_id.append(i)
                if min(s[0], e[0]) <= SURF_LEFT_THRESH_A:
                    left_nodes.add(i)
                if max(s[0], e[0]) >= SURF_RIGHT_THRESH_A:
                    right_nodes.add(i)

    # 2. Medium B spheres
    SURF_LEFT_THRESH_B = -half_L + R_B + gap_thresh
    SURF_RIGHT_THRESH_B = half_L - R_B - gap_thresh
    spheres_pos = np.zeros((N_B, 3), dtype=np.float64)
    if N_B > 0:
        spheres_pos = np.random.uniform(-half_L, half_L, size=(N_B, 3))
        for b in range(N_B):
            s_node = N_A + b
            if spheres_pos[b, 0] <= SURF_LEFT_THRESH_B:
                left_nodes.add(s_node)
            if spheres_pos[b, 0] >= SURF_RIGHT_THRESH_B:
                right_nodes.add(s_node)
                
    if not left_nodes or not right_nodes:
        return False
        
    pieces_s = np.ascontiguousarray(np.array(pieces_s, dtype=np.float64)) if pieces_s else np.zeros((0, 3), dtype=np.float64)
    pieces_e = np.ascontiguousarray(np.array(pieces_e, dtype=np.float64)) if pieces_e else np.zeros((0, 3), dtype=np.float64)
    pieces_cyl_id = np.ascontiguousarray(np.array(pieces_cyl_id, dtype=np.int64)) if pieces_cyl_id else np.zeros(0, dtype=np.int64)
    
    thresh_AA = 2 * R_A + gap_thresh
    thresh_AB = R_A + R_B + gap_thresh
    thresh_BB = 2 * R_B + gap_thresh
    
    adj = build_hybrid_adj(pieces_s, pieces_e, pieces_cyl_id, N_A, spheres_pos, N_B, thresh_AA, thresh_AB, thresh_BB)
    
    # BFS
    visited = np.zeros(total_nodes, dtype=np.bool_)
    queue = list(left_nodes)
    for u in queue:
        visited[u] = True
        
    head = 0
    while head < len(queue):
        curr = queue[head]
        head += 1
        if curr in right_nodes:
            return True
        neighbors = np.where(adj[curr])[0]
        for v in neighbors:
            if not visited[v]:
                visited[v] = True
                queue.append(v)
    return False

if __name__ == '__main__':
    # Warm up
    simulate_hybrid_percolation(10, 10)
    print("Hybrid simulation module ready!")
