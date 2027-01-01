-- Start Hammerspoon at login, so the shortcuts are always there.
hs.autoLaunch(true)

local function isLaptop(screen)
  return (screen:name() or ""):find("Built-in", 1, true) ~= nil
end

-- Moves the cursor to the laptop's display or the monitor, and focuses the front window there.
local function goTo(laptop)
  local target = hs.fnutils.find(hs.screen.allScreens(), function(screen)
    return isLaptop(screen) == laptop
  end)
  if not target then return end

  hs.mouse.absolutePosition(hs.geometry.rectMidPoint(target:fullFrame()))

  for _, win in ipairs(hs.window.orderedWindows()) do
    local screen = win:screen()
    if screen and screen:id() == target:id() then
      win:focus()
      return
    end
  end
end

-- The arrows match how the displays are arranged: monitor above, laptop below.
hs.hotkey.bind({ "ctrl", "alt" }, "up", function() goTo(false) end)
hs.hotkey.bind({ "ctrl", "alt" }, "down", function() goTo(true) end)
