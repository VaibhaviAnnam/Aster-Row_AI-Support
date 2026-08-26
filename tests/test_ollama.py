from ollama import chat
response = chat(
         model="qwen2.5:3b",     messages=[         {       
                "role": "user",           
                    "content": "What is RAG in one simple sentence?"     
                            }     
                            ] 
                            ) 
print(response.message.content)