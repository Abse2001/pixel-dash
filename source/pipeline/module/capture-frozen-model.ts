import { B, plan, routes } from "./layout-model"
const pours = JSON.parse(Bun.spawnSync(["git", "show", "dbfda3aaafb15c3a81eec5155486564b805d5aa0:source/pipeline/module/pours.json"]).stdout.toString())
await Bun.write(import.meta.dir + "/frozen-inputs/baseline-model.json.gz", Bun.gzipSync(JSON.stringify({ commit: "dbfda3aaafb15c3a81eec5155486564b805d5aa0", plan, routes, pours, items: B.items })))
