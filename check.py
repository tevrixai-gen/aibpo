from videosdk.agents import Agent
class D(Agent):
 async def on_enter(self): pass
 async def on_exit(self): pass
a=D('hi')
print(hasattr(a, 'session'))
