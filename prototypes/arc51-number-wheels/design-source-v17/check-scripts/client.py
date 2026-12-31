import asyncio, sys, base64
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
S=sys.argv[1]
CODE='''
import sys, FreeCAD as App, FreeCADGui as Gui
sys.path.insert(0, App.getUserAppDataDir()+"Mod/CockpitPanels")
import cockpitpanels
from cockpitpanels import panel_blank as pb, plate_stack as ps, export_layers as el
print("module", cockpitpanels.__file__)
print("workbenches", [w for w in Gui.listWorkbenches() if "ockpit" in w or "MCP" in w])
print("commands", [c for c in Gui.listCommands() if "ockpit" in c])
d=App.newDocument("UpgradeCheck"); pb.make_blank(d,6); ps.make_stack(d); d.recompute()
print("plates", [(b.Label,b.Shape.isValid(),round(b.Shape.Volume,2)) for b in el.find_plates(d)])
print("invalid", [o.Name for o in d.Objects if "Invalid" in o.State])
Gui.activeDocument().activeView().viewIsometric(); Gui.SendMsgToActiveView("ViewFit")
'''
async def main():
    async with stdio_client(StdioServerParameters(command="/opt/homebrew/bin/uvx",args=["freecad-mcp","--only-text-feedback"])) as (r,w):
        async with ClientSession(r,w) as s:
            await s.initialize()
            print("tools",len((await s.list_tools()).tools))
            async def call(n,a={}):
                x=await s.call_tool(n,a)
                for c in x.content:
                    if c.type=="text": print(f"[{n}]",c.text[:1800])
                    else: open(S+"/view.png","wb").write(base64.b64decode(c.data)); print(f"[{n}] image saved")
            await call("get_rpc_status"); await call("execute_code",{"code":CODE}); await call("get_view",{"view_name":"Isometric"})
asyncio.run(asyncio.wait_for(main(),50))
