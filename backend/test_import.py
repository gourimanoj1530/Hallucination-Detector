import traceback
try:
    import app.rag_service
    print('rag_service ok')
except Exception as e:
    traceback.print_exc()