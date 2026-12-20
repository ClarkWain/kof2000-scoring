-- Scoring HUD for the verified kof2000n program, MAME 0.289.
-- User-requested fixed round timer: 60, and full P1 health.
-- Scoring fields remain read-only.
local machine=manager.machine
assert(emu.romname()=='kof2000n','This HUD supports kof2000n only')
local mem=machine.devices[':maincpu'].spaces['program']
local cpu=machine.devices[':maincpu']
local screen=machine.screens[':screen']
local players={{base=0x108100},{base=0x108300}}
local timer_touched=false
local game_seen=false
local LOCK_P1_HEALTH=true
-- Override game writes only after the round timer has been observed.
-- Never intercept BIOS self-test writes, and never change P2 health.
p1_health_watch=mem:install_write_tap(0x108238,0x108239,'p1_full_health',function(address,data,mask)
 local pc=cpu.state['PC'].value
 if LOCK_P1_HEALTH and game_seen and pc>=0x10000 and pc<0x100000 then
  return (data & ~mask) | (0x0066 & mask)
 end
end)
-- Arm only when the game's verified countdown routine writes this word.
-- BIOS RAM tests also write it, but their PC is outside this code range.
timer_watch=mem:install_write_tap(0x10a7e6,0x10a7e7,'round_timer_active',function()
 local pc=cpu.state['PC'].value
 if pc>=0x3066c and pc<=0x306b0 then
  timer_touched=true;game_seen=true
 end
end)
timer_reset_subscription=emu.add_machine_reset_notifier(function()
 timer_touched=false;game_seen=false
 for _,p in ipairs(players) do
  p.previous=nil;p.delta=nil;p.until_tick=nil;p.credited=false
 end
end)
local function bcd(raw)
 local value,mult=0,1
 for i=1,8 do
  local digit=raw & 15
  if digit>9 then return nil end
  value=value+digit*mult;mult=mult*10;raw=raw>>4
 end
 return value
end
for i,p in ipairs(players) do
 p.tap=mem:install_write_tap(p.base+0xfc,p.base+0xff,'live_score_'..i,function()
  local pc=cpu.state['PC'].value
  -- Only the scoring routine can flag a credit; RAM restoration is ignored.
  if pc>=0x1b5aa and pc<=0x1b5c0 then p.credited=true end
 end)
end
local tick=0
score_hud_subscription=emu.add_machine_frame_notifier(function()
 tick=tick+1
 -- CPU byte order: BCD seconds at E6, sub-second countdown at E7.
 -- Never write during BIOS self-test, menus, or inactive countdown phases.
 if timer_touched then mem:write_u16(0x10a7e6,0x602f) end
 timer_touched=false
 for _,p in ipairs(players) do
  local value=bcd(mem:read_u32(p.base+0xfc))
  if value and p.previous and value>p.previous and p.credited then
   p.delta=value-p.previous;p.until_tick=tick+150
  elseif value and p.previous and value<p.previous then
   p.delta=nil;p.until_tick=nil
  end
  p.previous=value;p.value=value;p.credited=false
 end
end)
emu.register_frame_done(function()
 if not game_seen then return end
 for i,p in ipairs(players) do
  local x=(i-1)*160
  screen:draw_box(x+2,86,x+158,107,0xc0203448,0xc0101722)
  local value=p.value and tostring(p.value) or '--'
  local delta=p.delta and tick<=(p.until_tick or 0) and ('+'..p.delta) or '--'
  screen:draw_text(x+6,87,'P'..i..' BASE: '..value,0xffe5f4ff,0)
  screen:draw_text(x+6,96,'LAST: '..delta,0xffaee68a,0)
 end
end,'frame')
-- Exposed for a separate verification harness; never changes game state.
score_hud_read=function(i) return players[i].value,players[i].delta end
