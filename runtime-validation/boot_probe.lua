local m=manager.machine
local target=TARGET or 0
local cpu=m.devices[':maincpu']
local s=cpu.spaces['program']
local log=assert(io.open('../boot-probe.txt','w'))
for tag,port in pairs(m.ioport.ports) do
 for name,f in pairs(port.fields) do log:write(tag..' '..name..' '..tostring(f.mask)..'\n') end
end
local frame=0
chartap=s:install_write_tap(0x108170,0x108171,'character',function(a,d,mask)
 log:write(string.format('CHARWRITE F %d PC %X data %X mask %X\n',frame,cpu.state['PC'].value,d,mask))
end)
local function press(tag,mask,v)
 for _,f in pairs(m.ioport.ports[tag].fields) do if f.mask==mask then f:set_value(v) end end
end
frame_subscription=emu.add_machine_frame_notifier(function()
 frame=frame+1
 if frame>=1800 and frame<=2500 then
  for a=0x10a7fa,0x10a7fd do s:write_u8(a,target) end
 end
 press(':AUDIO_COIN',1,(frame>=300 and frame<305 or frame>=315 and frame<320) and 1 or 0)
 press(':AUDIO_COIN',2,frame>=300 and frame<305 and 1 or 0)
 press(':edge:joy:START',1,frame>=360 and frame<370 and 1 or 0)
 press(':edge:joy:START',4,frame>=400 and frame<410 and 1 or 0)
 local a=frame>=450 and frame<3000 and frame%60<10 and 1 or 0
 press(':edge:joy:JOY1',16,a);press(':edge:joy:JOY2',16,a)
 if frame>=480 and frame<=495 then log:write(string.format('INPUT %d %d %X %X\n',frame,a,m.ioport.ports[':edge:joy:JOY1']:read(),s:read_u16(0x300000))) end
 if frame%120==0 then
  log:write(string.format('F %d PC %X STATE %X P1 %X CHAR %X P2 %X\n',frame,cpu.state['PC'].value,s:read_u32(0x100000),s:read_u32(0x108100),s:read_u8(0x108170),s:read_u32(0x108300)));log:flush()
 end
 if frame==600 or frame==900 or frame==1200 or frame==1500 or frame==1800 then m.video:snapshot() end
 if frame==3000 then m.video:snapshot();m:save(string.format('char_%02x',target)) end
 if frame==3010 then m:exit() end
end)
