--
-- Shared pieces of the menus in the scroll style. The art is built by
-- tools/select_ui/build_menu_ui.py and holds 3 pixels per screen unit.
--
local MenuUI = {}

local UNIT = 1 / 3
local FONT_SIZE = 36
MenuUI.UNIT = UNIT
MenuUI.TEXT = ccc3(244, 234, 212)
MenuUI.GOLD = ccc3(255, 206, 74)
MenuUI.INK = ccc3(44, 30, 28)

-- Wide phones have a notch or a camera cutout at the sides.
function MenuUI.side() return display.width / display.height > 2 and 48 or 8 end

function MenuUI.image(frame, x, y)
    local sprite = display.newSprite('#' .. frame, x, y)
    sprite:setScale(UNIT)
    return sprite
end

-- Centered on y. Dark text for paper has no shadow.
function MenuUI.text(str, size, color, x, y, anchorX, onPaper)
    local label = CCLabelBMFont:create(str, onPaper and 'Fonts/ink.fnt' or
                                           'Fonts/pixel.fnt')
    label:setScale(size / FONT_SIZE)
    label:setAnchorPoint(CCPoint(anchorX or 0.5, 0.5))
    label:setPosition(x, y)
    label:setColor(color or MenuUI.TEXT)
    return label
end

-- The village from the main menu, darker so what is in front stands out
function MenuUI.addBackground(layer)
    local bg = display.newSprite('MenuBG.png', display.cx, display.cy)
    bg:getTexture():setAliasTexParameters()
    bg:setScale(math.max(1, display.width / bg:getContentSize().width))
    layer:addChild(bg, -5)
    layer:addChild(CCLayerColor:create(ccc4(20, 8, 16, 120)), -4)
end

function MenuUI.addTitle(layer, str)
    local x, y = MenuUI.side() + 68, display.height - 14
    layer:addChild(MenuUI.image('menu_title.png', x, y), 3)
    layer:addChild(MenuUI.text(str, 16, MenuUI.GOLD, x, y), 4)
end

-- A lacquered button. Positions on it are in screen units from its lower left.
function MenuUI.button(frame, icon, str, size, textX, textY, iconX, iconY,
                       listener)
    local function face(pressed)
        local bg = display.newSprite('#' .. frame)
        if icon then
            bg:addChild(display.newSprite('#' .. icon, iconX / UNIT,
                                          iconY / UNIT))
        end
        bg:addChild(MenuUI.text(str, size / UNIT, MenuUI.TEXT, textX / UNIT,
                                textY / UNIT))
        if pressed then bg:setColor(ccc3(190, 176, 160)) end
        return bg
    end
    local item = ui.newImageMenuItem({
        image = face(false),
        imageSelected = face(true),
        listener = listener
    })
    item:setScale(UNIT)
    return item
end

function MenuUI.backButton(listener)
    local item = MenuUI.button('menu_button.png', 'menu_icon_back.png', 'Back',
                               15, 42, 12, 15, 12, listener)
    item:setPosition(display.width - MenuUI.side() - 35, display.height - 14)
    return item
end

return MenuUI
