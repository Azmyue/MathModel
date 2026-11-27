import sys, time
import numpy as np
import pandas as pd
from numba import njit, prange

@njit(fastmath=True)
def dist_seg_seg(p1, q1, p2, q2):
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
def dist_pt_seg(pt, p1, q1):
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

@njit(fastmath=True)
def check_percolation_hybrid(pieces_s, pieces_e, pieces_cyl_id, N_A,
                             spheres_pos, N_B,
                             thresh_AA, thresh_AB, thresh_BB,
                             left_flags, right_flags):
    M_A = len(pieces_s)
    total_nodes = N_A + N_B
    adj = np.zeros((total_nodes, total_nodes), dtype=np.bool_)
    
    # 1. AA
    for i in range(M_A):
        c_i = pieces_cyl_id[i]
        p1 = pieces_s[i]
        q1 = pieces_e[i]
        for j in range(i + 1, M_A):
            c_j = pieces_cyl_id[j]
            if c_i == c_j or adj[c_i, c_j]:
                continue
            d = dist_seg_seg(p1, q1, pieces_s[j], pieces_e[j])
            if d <= thresh_AA:
                adj[c_i, c_j] = True
                adj[c_j, c_i] = True
                
    # 2. AB
    for i in range(M_A):
        c_i = pieces_cyl_id[i]
        p1 = pieces_s[i]
        q1 = pieces_e[i]
        for b in range(N_B):
            s_node = N_A + b
            if adj[c_i, s_node]:
                continue
            d = dist_pt_seg(spheres_pos[b], p1, q1)
            if d <= thresh_AB:
                adj[c_i, s_node] = True
                adj[s_node, c_i] = True
                
    # 3. BB
    for b1 in range(N_B):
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
                
    # BFS
    visited = np.zeros(total_nodes, dtype=np.bool_)
    queue = np.zeros(total_nodes, dtype=np.int64)
    q_len = 0
    for i in range(total_nodes):
        if left_flags[i]:
            visited[i] = True
            queue[q_len] = i
            q_len += 1
            
    head = 0
    while head < q_len:
        curr = queue[head]
        head += 1
        if right_flags[curr]:
            return True
        for v in range(total_nodes):
            if adj[curr, v] and not visited[v]:
                visited[v] = True
                queue[q_len] = v
                q_len += 1
    return False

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

def run_single_hybrid(N_A, N_B, L=10000.0, H_A=5000.0, R_A=30.0, R_B=200.0, gap_thresh=1.8):
    half_L = L / 2.0
    half_H = H_A / 2.0
    total_nodes = N_A + N_B
    left_flags = np.zeros(total_nodes, dtype=np.bool_)
    right_flags = np.zeros(total_nodes, dtype=np.bool_)
    
    SURF_LEFT_THRESH_A = -half_L + R_A + gap_thresh
    SURF_RIGHT_THRESH_A = half_L - R_A - gap_thresh
    
    pieces_s = []
    pieces_e = []
    pieces_cyl_id = []
    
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
                    left_flags[i] = True
                if max(s[0], e[0]) >= SURF_RIGHT_THRESH_A:
                    right_flags[i] = True
                    
    SURF_LEFT_THRESH_B = -half_L + R_B + gap_thresh
    SURF_RIGHT_THRESH_B = half_L - R_B - gap_thresh
    spheres_pos = np.zeros((N_B, 3), dtype=np.float64)
    if N_B > 0:
        spheres_pos = np.random.uniform(-half_L, half_L, size=(N_B, 3))
        for b in range(N_B):
            s_node = N_A + b
            if spheres_pos[b, 0] <= SURF_LEFT_THRESH_B:
                left_flags[s_node] = True
            if spheres_pos[b, 0] >= SURF_RIGHT_THRESH_B:
                right_flags[s_node] = True
                
    if not np.any(left_flags) or not np.any(right_flags):
        return False
        
    pieces_s = np.ascontiguousarray(np.array(pieces_s, dtype=np.float64)) if pieces_s else np.zeros((0, 3), dtype=np.float64)
    pieces_e = np.ascontiguousarray(np.array(pieces_e, dtype=np.float64)) if pieces_e else np.zeros((0, 3), dtype=np.float64)
    pieces_cyl_id = np.ascontiguousarray(np.array(pieces_cyl_id, dtype=np.int64)) if pieces_cyl_id else np.zeros(0, dtype=np.int64)
    
    thresh_AA = 2 * R_A + gap_thresh
    thresh_AB = R_A + R_B + gap_thresh
    thresh_BB = 2 * R_B + gap_thresh
    
    return check_percolation_hybrid(pieces_s, pieces_e, pieces_cyl_id, N_A, spheres_pos, N_B,
                                   thresh_AA, thresh_AB, thresh_BB, left_flags, right_flags)

if __name__ == '__main__':
    # Warmup
    run_single_hybrid(5, 10)
    
    L = 10000.0
    V_box = L**3
    H_A, R_A = 5000.0, 30.0
    R_B = 200.0
    V_A_nm3 = np.pi * (R_A**2) * H_A
    V_B_nm3 = (4.0 / 3.0) * np.pi * (R_B**3)
    V_A_um3 = V_A_nm3 / 1e9
    V_B_um3 = V_B_nm3 / 1e9
    cost_A_single = V_A_um3 * 1.05  # 0.01484403 yuan
    cost_B_single = V_B_um3 * 0.05  # 0.00167552 yuan
    
    print("=== Scanning Hybrid Optimization Grid (Medium A + Medium B) ===")
    TRIALS = 300
    grid_results = []
    
    # We test combinations of N_A from 0 to 10 and N_B from 0 to 100
    for N_A in range(0, 11):
        if N_A == 0:
            nb_list = [0, 50, 100, 200, 500]
        elif N_A in [1, 2, 3]:
            nb_list = [0, 10, 20, 30, 40, 50, 70, 100]
        elif N_A in [4, 5, 6]:
            nb_list = [0, 5, 10, 15, 20, 30, 40, 50]
        elif N_A in [7, 8]:
            nb_list = [0, 2, 5, 8, 10, 15, 20]
        else: # 9, 10
            nb_list = [0, 1, 2, 3, 5, 8]
            
        for N_B in nb_list:
            t0 = time.time()
            res = [run_single_hybrid(N_A, N_B) for _ in range(TRIALS)]
            t1 = time.time()
            prob = np.mean(res)
            cost = N_A * cost_A_single + N_B * cost_B_single
            vf_A = (N_A * V_A_nm3) / V_box * 100.0
            vf_B = (N_B * V_B_nm3) / V_box * 100.0
            total_vf = vf_A + vf_B
            grid_results.append({
                'N_A': N_A,
                'N_B': N_B,
                'VF_A_Percent': vf_A,
                'VF_B_Percent': vf_B,
                'Total_VF_Percent': total_vf,
                'Total_Cost_Yuan': cost,
                'PercolationProbability': float(prob),
                'Trials': TRIALS,
                'Time_s': float(t1 - t0)
            })
            if prob >= 0.85:
                print(f"N_A={N_A:2d}, N_B={N_B:3d} | Cost={cost:.6f}元 | Prob={prob:.4f} | Total_VF={total_vf:.4f}%")

    pd.DataFrame(grid_results).to_csv('/mnt/data20g/math-modeling/A2026_Huashu/results/q4_hybrid_results.csv', index=False)
    print("Optimization grid completed!")
