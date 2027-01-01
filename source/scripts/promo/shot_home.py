from playwright.sync_api import sync_playwright
from PIL import Image
W,H=Image.open('/home/claude/justujuu/source/assets/promo/screen-home.jpg').size
with sync_playwright() as p:
  b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':round(390*H/W)},device_scale_factor=3,timezone_id='Asia/Karachi');g=c.new_page()
  g.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort())
  s=c.new_cdp_session(g);s.send('Emulation.setEmulatedMedia',{'features':[{'name':'display-mode','value':'standalone'}]})
  g.goto('http://localhost:8765/start.html');g.wait_for_timeout(1500);g.add_style_tag(content='.newsline{display:none!important}');g.wait_for_timeout(500)
  g.screenshot(path='/tmp/promo/s.png')
  Image.open('/tmp/promo/s.png').convert('RGB').resize((W,H)).save('/tmp/promo/screen-home.jpg',quality=88)
