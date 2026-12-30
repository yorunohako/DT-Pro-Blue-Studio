-- Studio Blue • darktable 5.8 · the actions below address UI controls only.
local dt = require "darktable"
if not dt.configuration.has_gui then return end

local basics = "lib/modulegroups/quick access panel"
local scope = "views/darkroom/histogram/modes/"
local function basic()
  dt.gui.action(basics, 1)
end

local function show(op, page)
  return function()
    local path = "iop/" .. op
    -- An expanded module can be outside the current group. Showing it again
    -- asks the native view to select its group. Never toggle its processing.
    if dt.gui.action(path, "show") == 1 then dt.gui.action(path, "show", "off", 1) end
    dt.gui.action(path, "show", "on", 1)
    if page then dt.gui.action(path .. "/page", page, 1) end
  end
end

local function monitor(mode)
  return function() dt.gui.action(scope .. mode, "", "on", 1) end
end

local function capture()
  local stacks = dt.gui.libs.snapshots
  if #stacks >= stacks.max_snapshot then
    dt.print("快照已满，可在「快照」面板里移除不用的快照")
    return
  end
  local count = #stacks
  dt.gui.action("lib/snapshots/take snapshot", 1)
  if #stacks > count then dt.print("已取快照，调整后点「对比」查看变化") end
end

local function compare()
  if #dt.gui.libs.snapshots == 0 then
    dt.print("先点「取快照」记录一个对比起点")
    return
  end
  dt.gui.action("lib/snapshots/toggle last snapshot", 1)
end

local function layout()
  if not dt.gui.libs.snapshots.selected then
    dt.print("请先点「对比」，再切换并排或分割显示")
    return
  end
  dt.gui.action("lib/snapshots/side-by-side", 1)
end

local function row(name, items)
  local buttons = {}
  for i, item in ipairs(items) do
    buttons[i] = dt.new_widget("button") {
      name = "studio-" .. item[1], label = item[2], tooltip = item[3], clicked_callback = item[4]
    }
  end
  return dt.new_widget("box") {orientation="horizontal", name="studio-row-" .. name, table.unpack(buttons)}
end

local function mount()
  local panel = dt.new_widget("box") {
    name = "studio-blue-palette", orientation = "vertical",
    row("tone", {
      {"basic","基本","快速访问  ·  F6", basic},
      {"wb","白平衡","颜色校准 · 色适应。色温、色调滑块在「基本」中", show("channelmixerrgb", "CAT")},
      {"tone","影调","色调均衡器  ·  按明暗区域调整", show("toneequal")},
      {"curve","曲线","RGB 曲线  ·  F7", show("rgbcurve")}}),
    row("grade", {
      {"mix","混色","颜色均衡器  ·  F8", show("colorequal")},
      {"master","主控","RGB 色彩平衡  ·  全局调整", show("colorbalancergb", "master")},
      {"grade","分级","RGB 色彩平衡  ·  全局、阴影、中间调与高光", show("colorbalancergb", "4 ways")},
      {"lut","LUT","加载或切换 3D LUT", show("lut3d")}}),
    row("detail", {
      {"crop","裁剪","裁剪  ·  C", show("crop")},
      {"retouch","修饰","修饰与局部修复", show("retouch")},
      {"denoise","降噪","降噪  ·  图像分析", show("denoiseprofile")},
      {"lens","镜头","镜头校正", show("lens")}}),
    row("scopes", {
      {"hist","直方图","直方图  ·  Shift + 1", monitor("histogram")},
      {"wave","波形","波形图  ·  Shift + 2", monitor("waveform")},
      {"rgb","RGB","RGB 分量  ·  Shift + 3", monitor("RGB parade")},
      {"vector","矢量","矢量示波器  ·  Shift + 4", monitor("vectorscope")},
      {"dual","双图","波形与矢量  ·  Shift + 5", monitor("split")}}),
    row("compare", {
      {"snap","取快照","保存当前画面  ·  Shift + \\", capture},
      {"compare","对比","开关最近一次的快照对比  ·  \\", compare},
      {"side","换布局","对比时切换并排与分割显示  ·  Y", layout}})
  }
  dt.register_lib("studio_blue", "快速调整", true, false,
    {[dt.gui.views.darkroom] = {"DT_UI_CONTAINER_PANEL_LEFT_CENTER", 3000}}, panel, nil, nil)
end

-- register_lib reloads the current view. A RAW opened from Explorer may
-- still be switching from lighttable, so wait for the first completed pipe.
local mounted = false
local event_id = "studio_blue_ready"
local signal = "pixelpipe-processing-complete"
dt.register_event(event_id, signal, function()
  if mounted or dt.gui.current_view().id ~= "darkroom" then return end
  mounted = true
  dt.destroy_event(event_id, signal)
  mount()
  if dt.gui.current_view().id ~= "darkroom" then return end
  local preset = dt.gui.libs.modulegroups.active_preset
  -- Reloading a view rebuilds the full module list. Re-apply our own
  -- layout so darktable filters that list using the selected native tab.
  if preset == "Studio Blue" then
    dt.gui.action("lib/modulegroups/preset/Studio Blue", 1)
  elseif dt.gui.action(basics) == 1 then
    basic()
  end
end)
