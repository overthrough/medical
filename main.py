from fastapi import FastAPI, Query
from pydantic import BaseModel
from typing import List, Optional
from neo4j import GraphDatabase
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

driver = GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j", "password123"))
app = FastAPI()

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class Syndrome(BaseModel):
    syndrome_id: int
    name: str
    definition: str
    typical_performance: str
    common_disease: str

@app.get("/api/syndromes/search", response_model=List[Syndrome])
def search_syndromes(
    keyword: Optional[str] = Query(None, description="搜索关键词（支持名称、表现、疾病）")
):
    # 模糊检索：支持在名称、典型表现、常见疾病中查找
    query = """
    MATCH (s:Syndrome)
    WHERE $k IS NULL 
       OR toLower(s.name) CONTAINS toLower($k)
       OR toLower(s.typical_performance) CONTAINS toLower($k)
       OR toLower(s.common_disease) CONTAINS toLower($k)
    RETURN s LIMIT 50
    """
    
    results = []
    with driver.session() as session:
        records = session.run(query, k=keyword)
        for record in records:
            node = record["s"]
            results.append(Syndrome(
                syndrome_id=node.get("syndrome_id", 0),
                name=node.get("name", ""),
                definition=node.get("definition", ""),
                typical_performance=node.get("typical_performance", ""),
                common_disease=node.get("common_disease", "")
            ))
    return results

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)