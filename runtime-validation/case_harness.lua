local c=CASE
local m=manager.machine
local cpu=m.devices[':maincpu'];local s=cpu.spaces['program']
local f=assert(io.open(c.output..'.csv','w'))
f:write('frame,pc,p1state,p2state,p1char,p2char,score1,score2,hit2,index1,quota1,hp1,hp2,x1,x2,action1,action2\n')
local frame=0
local banklog=assert(io.open(c.output..'-banks.txt','w'))
local seenbanks={}
local function input(n,mask)
 local port=m.ioport.ports[':edge:joy:JOY'..n]
 for _,field in pairs(port.fields) do if field.enabled then field:set_value((mask & field.mask)~=0 and 1 or 0) end end
end
local function dump(name)
 local out=assert(io.open(c.output..name..'.ram','wb'));out:write(s:read_range(0x100000,0x10ffff,8));out:close()
 m.video:snapshot()
end
local taplog=assert(io.open(c.output..'-writes.csv','w'))
taplog:write('frame,pc,a4,address,data,mask,source,pending,return_address\n')
scoretap=s:install_write_tap(0x1081fc,0x1081ff,'score',function(a,data,mask)
 if frame>1 then
  local sp=cpu.state['SP'] or cpu.state['A7']
  local ra=sp and s:read_u32(sp.value) or 0
  taplog:write(string.format('%d,%X,%X,%X,%X,%X,%X,%X,%X\n',frame,cpu.state['PC'].value,cpu.state['A4'].value,a,data,mask,s:read_u32(0x1083b2),s:read_u32(0x108404),ra))
 end
end)
frame_subscription=emu.add_machine_frame_notifier(function()
 frame=frame+1
 for name,bank in pairs(m.memory.banks) do
  local ok,value=pcall(function() return bank.entry end)
  local key=name..'='..tostring(value)
  if ok and not seenbanks[key] then banklog:write(frame..' '..key..'\n');seenbanks[key]=true end
 end
 if frame==1 then
  -- Explicit experimental setup, never modify scoring fields or ROM.
  if c.x1 then s:write_u32(0x108118,c.x1<<16);s:write_u32(0x108318,c.x2<<16) end
  if c.energy then s:write_u16(0x1081e8,0x9000);s:write_u8(0x10ec79,3) end
  if c.verify_program then
   local out=assert(io.open(c.output..'-program.bin','wb'));out:write(s:read_range(0,0xfffff,8));out:close()
  end
  dump('-before')
  if c.recording then m.video:begin_recording(c.output..'.avi','avi') end
 end
 local mask=0
 for _,event in ipairs(c.inputs or {}) do if frame>=event[1] and frame<event[1]+event[2] then mask=mask | event[3] end end
 local mask2=c.p2mask or 0
 for _,event in ipairs(c.p2inputs or {}) do if frame>=event[1] and frame<event[1]+event[2] then mask2=mask2 | event[3] end end
 input(1,mask);input(2,mask2)
 if c.freeze_timer then s:write_u8(0x10a7e7,0x2f) end
 f:write(string.format('%d,%X,%X,%X,%X,%X,%X,%X,%X,%X,%X,%X,%X,%d,%d,%X,%X\n',frame,cpu.state['PC'].value,s:read_u32(0x108100),s:read_u32(0x108300),s:read_u16(0x108170),s:read_u16(0x108370),s:read_u32(0x1081fc),s:read_u32(0x1083fc),s:read_u8(0x1084b0),s:read_u8(0x108208),s:read_u8(0x108209),s:read_u16(0x108238),s:read_u16(0x108438),s:read_i16(0x108118),s:read_i16(0x108318),s:read_u16(0x108172),s:read_u16(0x108372)))
 if frame%30==0 and c.snapshots then m.video:snapshot() end
 if frame==c.frames then
  if c.recording then m.video:end_recording() end
  dump('-after');f:close();taplog:close();banklog:close();m:exit()
 end
end)
