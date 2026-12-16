# Read-only coarse-grid false-bridge witnesses

The actual coarse operator (`9ea74ea9…`) fails topology admission. This packet reads its PEC edge graph and finds actual shortest paths, then checks node/edge locations against the exact final4f whole-copper context. It neither edits native copper nor launches a solver. The native board's separate206nets/0opens/0shorts and actual export19 checks remain unchanged.

TX1P→TX1N crosses **inner1**, X=−8.1875mm, Z=0.3818mm, along Y=−19.04→−18.915→−18.79mm. Exact native P/N edges at that X are−18.9751923798/−18.8540384472mm, leaving0.12115393mm gap. The two PEC-edge midpoints−18.9775/−18.8525mm lie in different native metals but share the middle grid node, which lies in air.

The TX0P→HDMI_I2C_SDA transition is on **inner3**, X=−15.25mm, Z=−0.109mm, across the same three Y nodes. Exact SDA/TX0P edges are−18.975/−18.8561313540mm, leaving0.11886865mm gap. The reported foreign-net sample at(−13.1875,−19.79)mm is downstream inside SDA, not the actual bridge location.

Additional common Y planes−18.945 and−18.885mm lie strictly within both gaps; they provide PEC-test edge midpoints in air. Pinning only an air-node center does not guarantee separation. The exact quarterly-gap suggestions and original shortest paths are retained. These are **finite observed path witnesses**, not proof that no parallel bridge remains. SI owns mesh changes and must replay the full operator topology/resistance audit. No manufactured-board short or copper ECO is inferred. Rounded/circular features are represented with the pinned native context's stated polygon approximation; this is not new RF accuracy qualification.
