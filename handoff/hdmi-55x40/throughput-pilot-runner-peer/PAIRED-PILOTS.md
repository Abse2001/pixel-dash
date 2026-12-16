# Actual paired throughput readback

Both1000step runs completed normally with defaultFP/originalAABB on model fdc59/native4f. The full22669sample Gaussian was intentionally cut; no electrical/tail/settling qualification follows.

Independent `read-pilot.py` readback verifies the actual native1000iteration/grid6487728 markers,88finite strictly increasing two-column traces, et/ht1000samples, all saved hashes and reported memory/disk/no-stop guards. `compare-pilots.py` verifies all90 numeric arrays and native timestamp axes EXACTLY equal between1T and3T (maximum difference0).

Actualmarch:1T242.23s,3T197.64s.1T is22.56%slower for this short case; total1T pipeline 838.9055049939998s includes preprocessing/supervision and is not a march-rate prediction. No causal speed explanation or universal thread-scaling claim is made.

Pure arithmetic at the observed early rate:95934steps would take1T23238.09182s marching versus3T18960.39576s. The previously proposed budget includes twice scaled marching plus the observed nonmarch remainder:1T47072.861145s,3T38205.438796s. Both exceed the proposed26000s ceiling. This does not authorize a long run or assert how later throughput/tails will behave. Parent/owner must explicitly choose any revised budget/implementation; no horizon/source/FP/model change was made here.

Actual full pulse/window/tail evidence remains unavailable. Historical−44.76dB accepted energy residual is not converted to HDMI loss or a universal settling gate.
