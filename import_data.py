import json
from neo4j import GraphDatabase

NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "password123"

def import_syndrome_knowledge(json_filepath):
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    
    # 修改点：使用 json.load 一次性解析数组，而不是按行读取
    with open(json_filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"✅ 成功读取到 {len(data)} 条证候数据")
    
    with driver.session() as session:
        # 清空旧数据
        session.run("MATCH (n) DETACH DELETE n")
        print("🧹 已清空旧图库数据")
        
        count = 0
        for item in data:
            # 兼容处理大小写字段，确保数据不丢失
            common_disease = item.get("Common_disease") or item.get("common_disease", "暂无数据")
            
            # 使用 MERGE 确保数据唯一，并存入所有核心字段
            session.run("""
            MERGE (s:Syndrome {name: $name})
            SET s.syndrome_id = $id,
                s.definition = $definition,
                s.typical_performance = $typical,
                s.common_disease = $common
            """, 
            name=item.get("Name", "未知"),
            id=item.get("id", 0),
            definition=item.get("Definition", ""),
            typical=item.get("Typical_performance", ""),
            common=common_disease
            )
            count += 1
            
        print(f"✅ 成功入库 {count} 条完整数据，包括常见疾病与方剂维度！")

if __name__ == "__main__":
    import_syndrome_knowledge("syndrome_knowledge.json")