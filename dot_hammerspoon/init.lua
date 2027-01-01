-- Start Hammerspoon at login, so the shortcuts are always there.
hs.autoLaunch(true)

local function isLaptop(screen)
  return (screen:name() or ""):find("Built-in", 1, true) ~= nil
end

-- When an app has windows on both displays, macOS sometimes focuses the wrong one, so check and try again.
local retry
local function focus(win, tries)
  win:focus()
  if tries <= 1 then return end
  retry = hs.timer.doAfter(0.1, function()
    local focused = hs.window.focusedWindow()
    if not focused or focused:id() ~= win:id() then focus(win, tries - 1) end
  end)
end

-- Moves the cursor to the laptop's display or the monitor, and focuses the front window there.
local function goTo(laptop)
  local target = hs.fnutils.find(hs.screen.allScreens(), function(screen)
    return isLaptop(screen) == laptop
  end)
  if not target then return end
  if retry then retry:stop() end

  hs.mouse.absolutePosition(hs.geometry.rectMidPoint(target:fullFrame()))

  -- Full-screen apps can have a hidden toolbar window in front that cannot take focus; isStandard skips it.
  for _, win in ipairs(hs.window.orderedWindows()) do
    local screen = win:screen()
    if win:isStandard() and screen and screen:id() == target:id() then
      focus(win, 5)
      return
    end
  end
end

-- The arrows match how the displays are arranged: monitor above, laptop below.
hs.hotkey.bind({ "ctrl", "alt" }, "up", function() goTo(false) end)
hs.hotkey.bind({ "ctrl", "alt" }, "down", function() goTo(true) end)
