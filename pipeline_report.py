"""Reproducible synthetic pipeline report."""
import json
import sqlite3
from crm import intake, advance

def report(db):
    from crm import init
    init(db)
    result={key:0 for key in ("new","qualified","proposal","closed_won","closed_lost")}
    for stage,count in db.execute("SELECT stage,COUNT(*) FROM leads GROUP BY stage"):
        result[stage]=count
    closed=result["closed_won"]+result["closed_lost"]
    return {"stages":result,"total":sum(result.values()),"win_rate_closed_pct":round(100*result["closed_won"]/closed,2) if closed else None}

if __name__=="__main__":
    with sqlite3.connect(":memory:") as db:
        for i,stage in enumerate(("new","qualified","proposal","closed_won","closed_lost")):
            email=f"lead{i}@example.com"
            intake(db,email,"Synthetic lead","web")
            if stage=="closed_lost":
                advance(db,email,stage)
            elif stage!="new":
                for next_stage in ("qualified","proposal","closed_won"):
                    advance(db,email,next_stage)
                    if stage==next_stage: break
        print(json.dumps(report(db),indent=2))
