"""Independent FastAPI experiment using the installed package, not Code0.
Run: python fastapi_verification.py
Requires fastapi and the test client dependencies. No network, no repo files.
"""
import ast, inspect, json, unittest
import fastapi, starlette, pydantic
from fastapi import FastAPI, Depends, Query
from fastapi.testclient import TestClient
from fastapi import routing, applications
from fastapi.dependencies import utils as dependencies
from fastapi.openapi import utils as openapi

def evidence():
    symbols=[applications.FastAPI.include_router,routing.get_request_handler,
             dependencies.solve_dependencies,openapi.get_openapi]
    print("Package versions:",fastapi.__version__,starlette.__version__,pydantic.__version__)
    for symbol in symbols:
        print(symbol.__module__+"."+symbol.__qualname__,
              "source line",inspect.getsourcelines(symbol)[1])
    root=ast.parse(inspect.getsource(routing.get_request_handler))
    calls={node.func.id for node in ast.walk(root) if isinstance(node,ast.Call) and isinstance(node.func,ast.Name)}
    for name in ("solve_dependencies","run_endpoint_function","serialize_response"):
        print(" get_request_handler contains call to",name,":",name in calls)

events=[]
app=FastAPI()
def get_value(q:int=Query(gt=0)):
    events.append("dependency")
    return q*2
@app.get("/items")
def read_items(value:int=Depends(get_value)):
    events.append("endpoint")
    return {"value":value}

client=TestClient(app)
class TestFastAPI(unittest.TestCase):
    def setUp(self):
        events.clear();app.dependency_overrides.clear()
    def tearDown(self):app.dependency_overrides.clear()
    def test_execution_order(self):
        response=client.get("/items",params={"q":3})
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.json(),{"value":6})
        self.assertEqual(events,["dependency","endpoint"])
    def test_invalid_input(self):
        response=client.get("/items",params={"q":0})
        self.assertEqual(response.status_code,422)
        self.assertEqual(events,[])
    def test_override(self):
        def replacement():
            events.append("override")
            return 99
        app.dependency_overrides[get_value]=replacement
        response=client.get("/items")
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.json(),{"value":99})
        self.assertEqual(events,["override","endpoint"])
    def test_openapi(self):
        schema=app.openapi()
        self.assertIn("/items",schema["paths"])
        params=schema["paths"]["/items"]["get"]["parameters"]
        self.assertTrue(any(p["name"]=="q" and p["in"]=="query" for p in params))
if __name__=="__main__":
    evidence()
    unittest.main(verbosity=2)
