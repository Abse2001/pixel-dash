First localized numerical mesh repair; PCB copper and fixtures are unchanged.

Two native0.12mm horizontal strips had no strictly interior X-directed Yee row; addedY centers are -18.725 and -19.475mm. Two false bridges joined distinct copper through an air grid node; addedYplanes -18.945/-18.885 create E-edge midpoints inside the true gaps. Three local grading planes are added automatically. X/Z and all original planes remain unchanged. Nodes increase2.55% to6,487,728. Every non-grid XML byte restores exactly to the original EP model.

Actual native operator and graph now PASS all13target checks: eight TMDS conductors separately connect source to receiver; all eight star/ground anchors share one GND; signals are distinct and isolated from GND; no sampled foreign-copper aliases; all16legs realize50Ω with zeroPECbypass (maximum numerical error1.586µΩ). The target electrode count is nine, not the global graph count. This is topology/DC support, not AC convergence, deembedding, driver/sink or HDMI compliance.

The disk-efficient recipe is applied in memory with verified parent/raw/recipe hashes. No27MB duplicate deck is emitted. Preprocessing keeps the2GiB disk floor and4GiB child budget; source geometry validation is released from Python memory before launch. Native timestep remains printed1.26378e-14s. A separate1000-step performance pilot is running; it truncates the Gaussian and cannot establish physical settling.

Important local raw operator is preserved; this packet retains its hash, exact regeneration inputs and graph reports rather than duplicate26MB dumps. Independent REC recipe and graph replays also passed without an EM run.
