import { rename, rm } from "node:fs/promises"

// Every generator checks its pending result before replacing the frozen baseline.
export function assertDdrFreeze(kind?: "plan" | "pours" | "routes", candidate?: string) {
  // HDMI board: the measured rule (check-ddr-measured.py) replaces the protected-box digest of check-ddr-freeze.py
  const args = [process.env.PCB_PYTHON ?? "python3", import.meta.dir + "/check-ddr-measured.py"]
  if (kind && candidate) args.push("--candidate", kind, candidate)
  const check = Bun.spawnSync(args)
  if (check.exitCode !== 0) throw Error(check.stdout.toString() + check.stderr.toString())
}
export async function guardedWrite(path: string, value: string, kind: "plan" | "pours" | "routes") {
  const candidate = path + ".pending-ddr-freeze-" + crypto.randomUUID()
  try {
    await Bun.write(candidate, value)
    assertDdrFreeze(kind, candidate)
    await rename(candidate, path)
  } finally {
    await rm(candidate, { force: true })
  }
}

export function assertRenderedDdrFreeze(path?:string){
  const args=[process.env.PCB_PYTHON ?? "python3",import.meta.dir+"/check-rendered-freeze.py"]
  if(path)args.push(path)
  const check=Bun.spawnSync(args)
  if(check.exitCode!==0)throw Error(check.stdout.toString()+check.stderr.toString())
}
