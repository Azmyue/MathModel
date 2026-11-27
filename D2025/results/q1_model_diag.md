# CUMCM 2025 D Q1 flood-model diagnosis

Computed 2026-08-27 20:00 Asia/Shanghai from `flood_core.py` on the VPS. Every number below is from that run or from the official PDF/xlsx; none are invented. SSH credentials are not stored here.

## (a) Official Q1 wording

Source: `D题.pdf` (2 pages, pymupdf).

**初始水位**

> 假设巷道的断面是宽4 m，高3 m 的矩形，突水水流以0.1 m 的初始水位（水流首次到达后能够保持的高度）向前漫延。

**分流（水平+下行，平均分流；初始水位不变）**

> 当水流漫延到巷道的分叉节点处时，水流向水平巷道和下行巷道平均分流，且初始水位不变。

**上行**

The official text never uses the word 上行. The fork rule names only 水平巷道 and 下行巷道 as recipients of the equal split, so an uphill branch does not receive the 平均分流. The text does not say whether water that later ponds in a dead-end can overtop into that uphill neighbour.

**突水量**

> 以开始突水时间为零时刻，各突水点的突水量均为30 m³/min。

**问题1 必须输出什么**

> 问题1  若巷道的某一点发生突水，试分析水流过程，建立突水水流在巷道的流动漫延模型。

> 对附件1 和附件2 给出的两个矿井巷道网络，分别给出网络中各巷道水流的变化情况，其中附件1 中的突水点位置为A1 (5349.03,4931.90,10.00)，附件2 中的突水点位置为A2 (4143.12,4376.28,6.33)。将结果分别保存到文件result1-1.xlsx 和result1-2.xlsx 中（模板文件在附件3 中，所有结果均保留2 位小数，下同），其中端点水流到达时刻是指突水水流首次流经该点的时刻，巷道充满水时刻是指巷道中水流的水平面达到巷道最高点的时刻。

**附件3 result1 templates** (identical structure for result1-1.xlsx and result1-2.xlsx):

| sheet | columns | rows |
|---|---|---|
| 端点水流到达时刻 | 端点编号, 水流到达时刻（分钟） | header + 663 (P0000…) |
| 巷道水流充满时刻 | 巷道编号, 巷道充满水时刻（分钟） | header + 977 (H0000…) |

No hydrograph columns. Times in minutes, 2 decimal places.

## Model vs problem mismatches

- **Equal split vs volume-weighted.** Official and `02_assumptions.tex` item 4: 平均分流. Code `distribute()` sets `share[e] = w_in * V_sub(e)/ΣV_sub` (volume-weighted). Mine 1: 100/100 branching nodes exact volume-weighted, 0/100 equal-split, max |frac−1/k| = 0.5924813427490081. Mine 2: 6/6 volume-weighted, 0/6 equal, max |frac−1/k| = 0.4832114213480193. `09_evaluation.tex` / `04_model.tex` already describe volume-weighted; they contradict 02 and the official text.
- **No overflow.** Wavefront only walks `down_or_flat`. Mine 2 wets 28/663 nodes and 39/977 edges; 5 uphill wet→dry sills exist and 0 downhill/horizontal wet→dry leaks (the downhill closure is correctly exhausted). Mine 1 has every z = 10.00, 663/663 wet, 0 sills, so the hole is invisible there.
- **Horizontal v_Q.** Official gives no wave speed. Code uses v_Q = Q/(B·h0) = 0.5/(4×0.1) = 1.25 m/s on every horizontal edge, and `min(v_Q, v_Manning)` on slopes, with the full Q not the split discharge. Mine 1: 977/977 edges at v_Q. Mine 2: 223 horizontal, 754 sloped, 440 Manning-limited, 314 supply-limited.
- **n = 1/60.** Not in the official text. `N_MANNING = 1/60` in `flood_core.py`.
- **Wavefront ignores 分流.** `t_node` is Dijkstra with edge time L/v; share is used only for `t_fill`. Official 平均分流 is about the spreading flow, not only the later fill.
- **Conservation bookkeeping.** Paper 0.42% is Mine 1 tree+source reconstruction 1.004180955 (0.4180955%), from not reserving the horizontal source-edge gap. Pinch-edge `share = sum(both inflows)` is a separate over-assignment: naive Σ q_net over all wet edges is 5.623257517913782 (Mine 1, 315 pinch edges) and 3.2428121830192724 (Mine 2, 11 pinch edges). Mine 2 tree reconstruction sums to 1 (error 1.11e−16). Per-edge gap identity `q_net·Q·(t_fill−t_enter) = gap` is exact by construction.

## (b) Mine 2 lowest sill and overflow time

Current wet set: 28 nodes, 39 edges. z_wet in [3.74, 6.28]. Source H0399 on A2, s = 64.5777716450621 m from low end P0358 (z=6.28); high end P0351 (z=6.59) stays dry.

Pond gap of currently wet edges, Σ B(H−h0)L with B=4, H=3, h0=0.1:

- ΣL_wet = 7372.086861180108 m
- V_gap = 85516.20758968922 m³
- V_sheet = 2948.8347444720416 m³
- time to fill that gap at Q=0.5 m³/s: 2850.5402529896405 min = 47.50900421649401 h = 1.979541842353917 d

Five lowest sills (wet → dry uphill; sill_z = high endpoint z = dry-node z):

| edge | from | to | from_z | to_z | sill_z | dz | L (m) |
|---|---|---|---:|---:|---:|---:|---:|
| H0524 | P0441 | P0445 | 3.74 | 4.85 | 4.85 | 1.1099999999999994 | 28.829092944454427 |
| H0526 | P0442 | P0445 | 4.49 | 4.85 | 4.85 | 0.35999999999999943 | 426.62540430686965 |
| H0527 | P0441 | P0447 | 3.74 | 4.85 | 4.85 | 1.1099999999999994 | 200.02254622916885 |
| H0398 | P0357 | P0352 | 6.28 | 6.54 | 6.54 | 0.2599999999999998 | 396.7513334571171 |
| H0399 | P0358 | P0351 | 6.28 | 6.59 | 6.59 | 0.3099999999999996 | 396.09628589523504 |

Lowest rim = min z of dry neighbours = 4.85 m (three tied sills). Δz from min wet floor 3.74 m is 1.11 m < H=3 m, so free-surface overtopping fits in the tunnel.

Volume to raise a **horizontal** pond from the 0.1 m sheet to z=4.85 (depth = max(0, clip(z−z_floor,0,H)−h0) on currently wet edges):

- V_physical = 1274.4635582597705 m³
- t = V/Q = 2548.927116519541 s = **42.482118608659015 min = 0.708035310144317 h**

Crude alternative (both endpoints below z ⇒ extra B(H−h0)L; crossing ⇒ that times length fraction):

- V_crude = 8352.365425572058 m³
- t_crude = 278.41218085240195 min = 4.640203014206699 h

Primary figure is V_physical: at overflow the pond is only 1.11 m above the lowest floor, so tunnels are not 3 m full. V(z) samples (physical):

| z (m) | V_physical (m³) | t_physical (min) | V_crude (m³) | t_crude (min) |
|---:|---:|---:|---:|---:|
| 3.74 | 0.0 | 0.0 | 0.0 | 0.0 |
| 3.87875 | 1.710052777520966 | 0.057001759250698864 | 916.4886394738868 | 30.549621315796227 |
| 4.0175 | 35.88085765445677 | 1.1960285884818922 | 1832.9772789477736 | 61.09924263159245 |
| 4.15625 | 113.9009034717383 | 3.796696782391277 | 2749.4659184216603 | 91.64886394738868 |
| 4.295 | 235.77019022936508 | 7.859006340978836 | 3665.954557895547 | 122.1984852631849 |
| 4.43375 | 401.4887179273373 | 13.382957264244576 | 4582.443197369434 | 152.74810657898112 |
| 4.5725 | 611.056486565655 | 20.368549552188497 | 6805.150096984516 | 226.83833656615053 |
| 4.71125 | 920.0287635499891 | 30.667625451666304 | 7578.757761278287 | 252.62525870927624 |
| 4.85 | 1274.4635582597705 | 42.482118608659015 | 8352.365425572058 | 278.41218085240195 |

## (c) Extra nodes after overflowing the lowest sills

BFS from the dry endpoint along `down_or_flat`, counting currently-dry nodes (including the sill node).

| rank | edge | from→to | sill_z | n_new | new nodes (all z=4.85) |
|---:|---|---|---:|---:|---|
| 1 | H0524 | P0441→P0445 | 4.85 | 3 | P0445, P0446, P0447 |
| 2 | H0526 | P0442→P0445 | 4.85 | 3 | P0445, P0446, P0447 |
| 3 | H0527 | P0441→P0447 | 4.85 | 3 | P0445, P0446, P0447 |

All three lowest sills open the same 4.85 m terrace: **+3 nodes** (P0445, P0446, P0447). Wet count 28→31.

For context only (not the Q1-sill question): repeating lowest-sill overflow on the growing wet set

| step | sill_z | tied edges | +nodes | wet after | V_physical on then-wet edges (m³) | t (min) |
|---:|---:|---|---:|---:|---:|---:|
| 1 | 4.85 | H0524, H0526, H0527 (3) | 3 | 31 | 1274.4635582597705 | 42.482118608659015 |
| 2 | 6.42 | H0529, H0530 (2) | 4 | 35 | 19341.150707864414 | 644.7050235954805 |
| 3 | 6.43 | H0535, H0536 (2) | 90 | 125 | 21333.199780384082 | 711.1066593461361 |
| 4 | 5.58 | H0238, H0239 (2) | 2 | 127 | 7109.694203221559 | 236.98980677405197 |
| 5 | 5.59 | H0685 (1) | 9 | 136 | 7210.731439359195 | 240.35771464530652 |
| 6 | 5.62 | H0242, H0684, H0686 (3) | 1 | 137 | 7533.77875214151 | 251.125958404717 |
| 7 | 6.54 | H0398 (1) | 1 | 138 | 37857.02983124343 | 1261.900994374781 |
| 8 | 6.59 | H0397, H0399 (2) | 2 | 140 | 43940.24495451707 | 1464.6748318172356 |

Later-step V is the volume to raise the *then-current* wet-edge pond to that sill, not an increment from t=0 of the original 28-node pond. After 8 steps the wet set is 140/663. Step 3 (sill 6.43, H0535/H0536) is the big jump (+90). Original 4th/5th sills H0398/H0399 (source side, z=6.54/6.59) only add 1 and 3 nodes if opened from the *original* wet set.

## Mine 1 overflow check

All z = 10.0. Wet nodes 663/663, wet edges 977/977, dry nodes 0, sills 0. Pond gap of all edges 1456462.324779169 m³. Uphill overflow is undefined and unnecessary: there is no dry node.

## Share assignment and conservation

**Assignment: volume-weighted, not equal split.** Example Mine 2 node P0358 (k=2, children H0964/H0968): actual fractions 0.7474473248617356 / 0.25255267513826446 = volume fractions, vs equal 0.5/0.5 (dev 0.2474473248617356).

| mine | tree-fill Σq vs 1 | rel % | naive Σ q_net all wet | pinch edges |
|---|---:|---:|---:|---:|
| 1 | 1.0041809551519871 | 0.41809551519871313 | 5.623257517913782 | 315 |
| 2 | 0.9999999999999999 | 1.1102230246251565e-14 | 3.2428121830192724 | 11 |

Paper `04_model.tex` / `09_evaluation.tex` “全网守恒误差 0.42%” matches Mine 1’s 0.418% source-gap leak, not the pinch sum. Volume identity on edges that have share is exact (difference 0).

## (d) Recommended model upgrade (5 sentences)

Keep the official first-wetting rule (water only enters 水平 and 下行 at a dry fork) but add an event: when the communicating wet pond's horizontal free surface reaches a dry neighbour floor, that sill edge becomes a new source and a down_or_flat BFS is run from the newly wet node. On Mine 2 the lowest sill is z=4.85 (H0524 P0441→P0445, H0526 P0442→P0445, H0527 P0441→P0447); raising the current 0.1 m sheet to that plane takes 1274.4635582597705 m3, i.e. 42.482118608659015 min at Q=0.5 m3/s, and all five sill heads are < H=3 m so free-surface overtopping fits inside the tunnel. That first overflow only newly wets 3 nodes (P0445, P0446, P0447); a repeated-sill cascade is required (step 3 at z=6.43 newly wets 90 nodes and eight steps reach 140/663), so a single overtop does not make the Mine 2 map complete. Align filling shares with the official 平均分流, or keep volume-weighted shares but rewrite 02_assumptions.tex item 4; reserve the source-edge gap on horizontal sources (Mine 1 tree-fill sum is 1.004180955, 0.418%) and stop adding both-end inflows on pinch edges (naive sum of sim q_net is 5.623 on Mine 1 and 3.243 on Mine 2). If v_Q=Q/(B*h0)=1.25 m/s and n=1/60 are kept (neither is in the official text), apply v_Q to the local discharge after a split rather than feeding every branch the full 0.5 m3/s, which is the other reason the present 漫延 looks too fast on side branches and too small on Mine 2.
