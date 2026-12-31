--
-- SelectLayer
--
local roles = require 'data.fighter_roles'

local FONT = 'Fonts/pixel.fnt'
local FONT_SIZE = 36
local UNIT = 1 / 3 -- SelectUI.png holds 3 pixels per screen unit
local TILE_SCALE = 0.65
local TILE_W, TILE_H = 70 * TILE_SCALE, 130 * TILE_SCALE
local ROW_GAP = 6
local INFO_W, INFO_H = 164, 104
local GRID_BOTTOM, GRID_TOP = 69, 252
local TEAM_Y, TEAM_H = 20, 46

local COLOR_TEXT = ccc3(244, 234, 212)
local COLOR_SOFT = ccc3(214, 206, 190)
local COLOR_HINT = ccc3(244, 214, 130)
local ROLE_COLORS = {
    Frontliner = ccc3(92, 158, 222),
    Bruiser = ccc3(232, 130, 62),
    Assassin = ccc3(222, 74, 84),
    Ranged = ccc3(236, 190, 66),
    Summoner = ccc3(160, 124, 224),
    Controller = ccc3(64, 190, 170),
    Support = ccc3(112, 200, 84)
}
local RANDOM = 'Random'
local RANGE_LEVEL = {Close = 1, Mid = 2, Long = 3}

-- Every field this screen sets on itself, cleared again by init()
local SCREEN_FIELDS = {
    '_guideHidden', '_guideLayer', '_guideMenuItems', '_guideWidth',
    '_guideX', '_heroHalfImage', '_heroName', '_infoLayer', '_markedButton',
    '_portraitWindow', '_prompt', '_promptX', '_randomButton', '_scroll',
    '_scrollThumb', '_scrollTotal', '_scrollTrack', '_selectImg',
    '_slotFrame', '_teamLayer', 'activeSlot', 'enableCustomSelect',
    'filterButtons', 'gridRight', 'gridX', 'infoX', 'mode', 'picks',
    'selectButtons', 'selectHero', 'selectNameList', 'teamSize', 'teamSlots'
}

-- A fighter missing from the data file still works, just without role details.
local function roleOf(name)
    return roles.fighters[name] or {tags = {}, blurb = ''}
end

local function newText(str, size, color, x, y, anchorX)
    local label = CCLabelBMFont:create(str, FONT)
    label:setScale(size / FONT_SIZE)
    label:setAnchorPoint(CCPoint(anchorX or 0, 1))
    label:setPosition(x, y)
    label:setColor(color or COLOR_TEXT)
    return label
end

local function newImage(frame, x, y, scale)
    local sprite = display.newSprite('#' .. frame, x, y)
    sprite:setScale(scale or UNIT)
    return sprite
end

local function newPanel(x, y, width, height)
    local frame = display.newSpriteFrame('ui_panel.png')
    local panel = CCScale9Sprite:createWithSpriteFrame(frame,
                                                       CCRect(15, 15, 18, 18))
    panel:setPreferredSize(CCSize(width / UNIT, height / UNIT))
    panel:setScale(UNIT)
    panel:setAnchorPoint(CCPoint(0, 0))
    panel:setPosition(x, y)
    return panel
end

-- A lacquered button from the menu sheet, the same as in the main menu
local function newButton(frame, icon, str, size, textX, textY, iconX, iconY,
                         listener)
    local function face(pressed)
        local bg = display.newSprite('#' .. frame)
        local symbol = display.newSprite('#' .. icon, iconX / UNIT, iconY / UNIT)
        bg:addChild(symbol)
        local label = CCLabelBMFont:create(str, FONT)
        label:setScale(size / UNIT / FONT_SIZE)
        label:setPosition(textX / UNIT, textY / UNIT)
        label:setColor(COLOR_TEXT)
        bg:addChild(label)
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

-- Split a sentence into lines that fit the given width.
local function wrapText(str, size, width)
    local probe = CCLabelBMFont:create('', FONT)
    local lines, line = {}, ''
    for word in string.gmatch(str, '%S+') do
        local try = line == '' and word or line .. ' ' .. word
        probe:setString(try)
        if line ~= '' and probe:getContentSize().width * size / FONT_SIZE >
            width then
            lines[#lines + 1] = line
            line = word
        else
            line = try
        end
    end
    if line ~= '' then lines[#lines + 1] = line end
    return lines
end

function SelectLayer:init()
    log('Initial SelectLayer...')

    -- A new screen can get the memory address of an old one, and Lua then
    -- still finds the old one's fields. Never start from those.
    for _, field in ipairs(SCREEN_FIELDS) do self[field] = nil end

    self.mode = _G.mode
    self.enableCustomSelect = _G.enableCustomSelect
    -- You plus the teammates you can choose
    self.teamSize = 1
    if self.enableCustomSelect then
        local isFour = self.mode == GameMode.FourVsFour or self.mode ==
                           GameMode.HardCore_4Vs4
        self.teamSize = isFour and 4 or 3
    end
    -- Per slot: nil is still open, RANDOM, or a fighter's name
    self.picks = {}
    self.activeSlot = 1

    self._heroName = nil
    self._heroHalfImage = nil

    self.selectHero = nil

    tools.addSprites('Record.plist', 'Record2.plist', 'Select.plist',
                     'UI.plist', 'Report.plist', 'Ougis.plist', 'Ougis2.plist',
                     'Map.plist', 'Gears.plist', 'SelectUI.plist', 'SkillIcons.plist',
                     'MenuUI.plist')

    -- if CC_TARGET_PLATFORM == CC_PLATFORM_ANDROID then
    -- if not KTools:checkMD5() then
    -- 	SimpleAudioEngine:sharedEngine():stopBackgroundMusic()
    -- 	CCDirector:sharedDirector():end()
    -- 	return false
    -- end
    -- end

    local width, height = display.width, display.height

    -- The village from the main menu, darker so the fighters stand out
    local bg = display.newSprite('MenuBG.png', display.cx, display.cy)
    bg:getTexture():setAliasTexParameters()
    bg:setScale(math.max(1, width / bg:getContentSize().width))
    self:addChild(bg, -5)
    self:addChild(CCLayerColor:create(ccc4(20, 8, 16, 120)), -4)

    -- Wide phones have a notch or a camera cutout at the sides.
    local safe = width / height > 2 and 48 or 8
    self.infoX = safe
    self.gridX = safe + INFO_W + 8
    self.gridRight = width - safe

    local title = newImage('menu_title.png', safe + 68, height - 14)
    self:addChild(title, 3)
    self:addChild(newText('Character select', 16, ccc3(255, 206, 74), safe + 68,
                          height - 6, 0.5), 4)

    self._promptX = (safe + 136 + width - safe - 70) / 2
    self:initInfoPanel()
    self:initFilters()
    self:initGrid()
    self:initTeamBar()

    self:setFilter('All')
    local first = self.selectButtons[1]
    self.selectHero = first._charName
    self:showFighter(first._charName)
    self:moveMarker(first)

    local menuY = TEAM_Y + TEAM_H / 2
    local start_btn = newButton('menu_go.png', 'menu_icon_battle.png', 'Start',
                                20, 36, 14, 36, 33,
                                -- call c++ layer function
                                function() self:startGame() end)
    start_btn:setPosition(self.gridRight - 36, menuY)
    local skill_btn = newButton('menu_skill.png', 'menu_icon_skill.png',
                                'Skills', 13, 22, 13, 22, 31, handler(self,
                                                                      SelectLayer.onSkillMenuButtonClick))
    skill_btn:setPosition(self.gridRight - 98, menuY)
    -- Phones without a back key need this button too
    local back_btn = newButton('menu_button.png', 'menu_icon_back.png', 'Back',
                               15, 42, 12, 15, 12, backToStartMenu)
    back_btn:setPosition(width - safe - 35, height - 14)
    local menu = ui.newMenu({start_btn, skill_btn, back_btn})
    menu:setPosition(0, 0)
    self:addChild(menu, 5)

    if save.isBGM() then audio.playMusic(ns.music.SELECT_MUSIC, true) end
end

--
-- Fighter details on the left
--
function SelectLayer:initInfoPanel()
    -- Wide portraits are cut off at the panel edge instead of covering the grid.
    local group = TouchGroup:create()
    self:addChild(group, 2)
    local window = Layout:create()
    window:setSize(CCSize(INFO_W, 180))
    window:setPosition(CCPoint(self.infoX, 116))
    window:setClippingType(LAYOUT_CLIPPING_SCISSOR)
    window:setClippingEnabled(true)
    group:addWidget(window)
    self._portraitWindow = window

    self:addChild(newPanel(self.infoX, TEAM_Y + 2, INFO_W, INFO_H), 4)
    self._infoLayer = display.newLayer()
    self:addChild(self._infoLayer, 5)
end

function SelectLayer:showFighter(name)
    local info = roleOf(name)

    if self._heroHalfImage then self._heroHalfImage:removeFromParent() end
    local half = ImageView:create()
    half:loadTexture(name .. '_half.png', UI_TEX_TYPE_PLIST)
    half:setAnchorPoint(CCPoint(0.5, 1))
    half:setPosition(CCPoint(INFO_W / 2, 180))
    self._portraitWindow:addChild(half)
    self._heroHalfImage = half

    self._infoLayer:removeAllChildrenWithCleanup(true)
    local layer = self._infoLayer
    local left, top = self.infoX, TEAM_Y + 2 + INFO_H
    local right = left + INFO_W

    local font = display.newSprite('#' .. name .. '_font.png', left + 2,
                                   top + 2)
    font:setAnchorPoint(CCPoint(0, 0))
    font:setScale(font:getContentSize().width > 150 and 0.8 or 0.9)
    layer:addChild(font)
    self._heroName = font

    if not info.primary then return end

    layer:addChild(newImage('role_' .. info.primary .. '.png', left + 12,
                            top - 14))
    layer:addChild(newText(info.primary, 16, ROLE_COLORS[info.primary],
                           left + 22, top - 5))
    if info.secondary then
        layer:addChild(newImage('role_' .. info.secondary .. '.png', left + 12,
                                top - 31))
        layer:addChild(newText(info.secondary, 13, COLOR_SOFT, left + 22,
                               top - 23))
    end

    layer:addChild(newText(info.range .. ' range', 12, COLOR_TEXT, right - 7,
                           top - 6, 1))
    for i = 1, 3 do
        local dot = newImage('ui_dot.png', right - 34 + (i - 1) * 11, top - 26)
        dot:setScaleX(9 / 12)
        dot:setScaleY(5 / 12)
        dot:setColor(i <= RANGE_LEVEL[info.range] and COLOR_HINT or
                         ccc3(74, 68, 70))
        layer:addChild(dot)
    end

    -- Specialties, shrunk a little when three long ones share the line.
    local size, texts, total = 11, {}, 0
    for i, tag in ipairs(info.tags) do
        texts[i] = newText(tag, size, COLOR_TEXT, 0, top - 41)
        total = total + texts[i]:getContentSize().width * size / FONT_SIZE
    end
    local room = INFO_W - 14 - #texts * 5 - (#texts - 1) * 3
    local shrink = math.min(1, room / math.max(total, 1))
    local x = left + 7
    for _, text in ipairs(texts) do
        local w = text:getContentSize().width * size / FONT_SIZE * shrink + 5
        local back = newImage('ui_dot.png', x + w / 2, top - 47)
        back:setScaleX(w / 12)
        back:setScaleY(13 / 12)
        back:setColor(ccc3(66, 56, 60))
        layer:addChild(back)
        text:setScale(size / FONT_SIZE * shrink)
        text:setAnchorPoint(CCPoint(0, 0.5))
        text:setPosition(x + 3, top - 47)
        layer:addChild(text, 1)
        x = x + w + 3
    end

    for i, line in ipairs(wrapText(info.blurb, 12, INFO_W - 14)) do
        layer:addChild(newText(line, 12, COLOR_TEXT, left + 7,
                               top - 57 - (i - 1) * 13))
    end
end

--
-- Role filters
--
function SelectLayer:initFilters()
    local names = {'All'}
    for _, role in ipairs(roles.order) do names[#names + 1] = role end

    self.filterButtons = {}
    local items = {}
    local step = (self.gridRight - self.gridX) / #names
    for i, name in ipairs(names) do
        local item = ui.newImageMenuItem({
            image = '#filter_' .. name .. '_off.png',
            imageSelected = '#filter_' .. name .. '_on.png',
            x = self.gridX + (i - 0.5) * step,
            y = 273.5,
            listener = function()
                audio.playSound(ns.menu.SELECT_SOUND)
                self:setFilter(name)
            end
        })
        item:setScale(UNIT)
        self.filterButtons[name] = item
        items[i] = item
    end
    local menu = ui.newMenu(items)
    menu:setPosition(0, 0)
    self:addChild(menu, 10)
end

-- Main role first, then fighters who have it as their second role.
function SelectLayer:setFilter(role)
    for name, item in pairs(self.filterButtons) do
        if name == role then item:selected() else item:unselected() end
    end

    local shown = {self._randomButton}
    for _, field in ipairs({'primary', 'secondary'}) do
        for _, btn in ipairs(self.selectButtons) do
            local all = role == 'All' and field == 'primary'
            if all or roleOf(btn._charName)[field] == role then
                shown[#shown + 1] = btn
            end
        end
    end

    local width = self._scroll:getSize().width
    local columns = math.floor((width - 6 + 2) / (TILE_W + 2))
    local gap = (width - 6 - columns * TILE_W) / (columns - 1)
    local rows = math.ceil(#shown / columns)
    local viewHeight = GRID_TOP - GRID_BOTTOM
    local total = math.max(rows * (TILE_H + ROW_GAP) + 6, viewHeight)
    self._scroll:setInnerContainerSize(CCSize(width, total))

    for _, btn in ipairs(self.selectButtons) do
        btn:setVisible(false)
        btn:setTouchEnabled(false)
    end
    for i, btn in ipairs(shown) do
        local column = (i - 1) % columns
        local row = math.floor((i - 1) / columns)
        btn:setPosition(CCPoint(column * (TILE_W + gap),
                                total - 3 - TILE_H - row * (TILE_H + ROW_GAP)))
        btn:setVisible(true)
        btn:setTouchEnabled(true)
    end

    self._scroll:jumpToTop()
    self._scrollTotal = total
    self:moveMarker(self._markedButton)
    self:updateScrollBar()
end

--
-- Fighter grid
--
function SelectLayer:initGrid()
    local group = TouchGroup:create()
    self:addChild(group, 5)

    local scroll = ScrollView:create()
    scroll:setDirection(SCROLLVIEW_DIR_VERTICAL)
    scroll:setSize(CCSize(self.gridRight - self.gridX, GRID_TOP - GRID_BOTTOM))
    scroll:setPosition(CCPoint(self.gridX, GRID_BOTTOM))
    scroll:setClippingType(LAYOUT_CLIPPING_SCISSOR)
    scroll:setTouchEnabled(true)
    scroll:setBounceEnabled(true)
    group:addWidget(scroll)
    self._scroll = scroll

    self.selectButtons = {}
    self.selectNameList = {}
    for i, name in ipairs(ns.CharactersLayout) do
        local btn = SelectButton:create(name .. '_tile.png')
        btn._selectLayer = self
        btn._charName = name
        btn._clickOnRelease = true
        btn:setScale(TILE_SCALE)

        local role = roleOf(name).primary
        if role then
            local badge = ImageView:create()
            badge:loadTexture('badge_' .. role .. '.png', UI_TEX_TYPE_PLIST)
            badge:setScale(UNIT / TILE_SCALE)
            badge:setPosition(CCPoint(11, 117))
            btn:addChild(badge)
        end

        scroll:addChild(btn)
        self.selectButtons[i] = btn
        self.selectNameList[i] = name
    end
    self:setSelectList(table.toCCArray(self.selectNameList))

    -- Leaves the current slot to chance. Always the first tile.
    local random = Button:create()
    random:loadTextures('ui_random.png', 'ui_random.png', nil,
                        UI_TEX_TYPE_PLIST)
    random:setPressedActionEnabled(false)
    random:setAnchorPoint(CCPoint(0, 0))
    random:setScale(TILE_SCALE)
    random:addTouchEventListener(function(_, event)
        if event ~= ns.TouchEventType.ended or not self.activeSlot then
            return
        end
        audio.playSound('Audio/Menu/confirm2.ogg')
        self:fillSlot(RANDOM)
    end)
    scroll:addChild(random)
    self._randomButton = random

    local marker = ImageView:create()
    marker:loadTexture('1p.png', UI_TEX_TYPE_PLIST)
    marker:setScale(1.3)
    marker:setTouchEnabled(false)
    marker:runAction(CCRepeatForever:create(CCBlink:create(0.6, 1)))
    scroll:addChild(marker, 500)
    self._selectImg = marker

    local barX = self.gridRight - 1.5
    local track = newImage('ui_dot.png', barX, GRID_TOP)
    track:setAnchorPoint(CCPoint(0.5, 1))
    track:setScaleX(3 / 12)
    track:setScaleY((GRID_TOP - GRID_BOTTOM) / 12)
    track:setColor(ccc3(20, 16, 20))
    self:addChild(track, 6)
    local thumb = newImage('ui_dot.png', barX, GRID_TOP)
    thumb:setAnchorPoint(CCPoint(0.5, 1))
    thumb:setScaleX(3 / 12)
    thumb:setColor(ccc3(236, 190, 66))
    self:addChild(thumb, 7)
    self._scrollTrack, self._scrollThumb = track, thumb

    self:scheduleUpdateWithPriorityLua(function() self:updateScrollBar() end, 0)
end

function SelectLayer:updateScrollBar()
    local view = GRID_TOP - GRID_BOTTOM
    local total = self._scrollTotal
    local needed = total > view + 1
    self._scrollTrack:setVisible(needed)
    self._scrollThumb:setVisible(needed)
    if not needed then return end

    -- 0 at the top of the list, 1 at the bottom, also while it bounces.
    local offset = -self._scroll:getInnerContainer():getPositionY()
    local progress = 1 - math.min(1, math.max(0, offset / (total - view)))
    local size = view * view / total
    self._scrollThumb:setScaleY(size / 12)
    self._scrollThumb:setPositionY(GRID_TOP - progress * (view - size))
end

function SelectLayer:moveMarker(btn)
    self._markedButton = btn
    if not self._selectImg or not btn then return end
    if btn:isVisible() then
        self._selectImg:setPosition(CCPoint(
                                        btn:getPositionX() + TILE_W / 2,
                                        btn:getPositionY() + TILE_H / 2))
    else
        self._selectImg:setPosition(CCPoint(-1000, -1000))
    end
end

--
-- Team bar. The role overview is a guide only: it never limits a pick.
--
function SelectLayer:initTeamBar()
    local x = self.gridX
    self:addChild(newPanel(x, TEAM_Y, self.gridRight - x - 126, TEAM_H), 4)
    self._teamLayer = display.newLayer()
    self:addChild(self._teamLayer, 5)

    self.teamSlots = {}
    local top = TEAM_Y + TEAM_H
    local names = {'You', 'Ally 1', 'Ally 2', 'Ally 3'}
    for i = 1, self.teamSize do
        local slotX = x + 22 + (i - 1) * 36
        local item = ui.newImageMenuItem({
            image = '#ui_slot.png',
            x = slotX,
            y = top - 18,
            listener = function() self:onSlotClick(i) end
        })
        item:setScale(UNIT)
        self.teamSlots[i] = {x = slotX, y = top - 18, item = item}
        self._teamLayer:addChild(newText(names[i], 11, COLOR_SOFT, slotX,
                                         top - 31, 0.5))
    end
    local items = {}
    for i, slot in ipairs(self.teamSlots) do items[i] = slot.item end
    local slotMenu = ui.newMenu(items)
    slotMenu:setPosition(0, 0)
    self._teamLayer:addChild(slotMenu)

    self._slotFrame = newImage('ui_slot_frame.png', 0, 0)
    self._slotFrame:runAction(CCRepeatForever:create(
                                  transition.sequence({
            CCFadeTo:create(0.5, 90), CCFadeTo:create(0.5, 255)
        })))
    self._teamLayer:addChild(self._slotFrame, 3)
    self:updateTeam()

    if self.teamSize == 1 then
        for i, line in ipairs(wrapText('Tap a fighter to preview, tap again to pick. ' ..
                                           'Start without a pick for a random fighter.',
                                       11, self.gridRight - x - 126 - 54)) do
            self._teamLayer:addChild(newText(line, 11, COLOR_TEXT, x + 46,
                                             top - 4 - (i - 1) * 12))
        end
        return
    end

    local guideX = x + 10 + self.teamSize * 36
    self._guideLayer = display.newLayer()
    self:addChild(self._guideLayer, 5)
    self._guideX = guideX
    self._guideWidth = self.gridRight - 126 - guideX - 6
    self._guideHidden = save.getBool('hideTeamGuide')

    self._guideMenuItems = {}
    for _, hide in ipairs({true, false}) do
        local item = ui.newImageMenuItem({
            image = hide and '#ui_hide.png' or '#ui_show.png',
            listener = function()
                audio.playSound(ns.menu.SELECT_SOUND)
                self._guideHidden = hide
                save.bool('hideTeamGuide', hide)
                save.flush()
                self:updateTeamGuide()
            end
        })
        item:setScale(UNIT)
        self._guideMenuItems[hide] = item
    end
    local menu = ui.newMenu({
        self._guideMenuItems[true], self._guideMenuItems[false]
    })
    menu:setPosition(self.gridRight - 126 - 20, TEAM_Y + TEAM_H - 12)
    self:addChild(menu, 6)
    self:updateTeamGuide()
end

-- Show a fighter in a slot: a preview is see-through, a pick is solid.
function SelectLayer:showInSlot(index, name, isPreview)
    local slot = self.teamSlots[index]
    if slot.sprite then
        slot.sprite:removeFromParent()
        slot.sprite = nil
    end
    if not name then return end
    if name == RANDOM then
        slot.sprite = newImage('ui_slot_random.png', slot.x, slot.y)
    else
        slot.sprite = display.newSprite('#' .. name .. '_small.png', slot.x,
                                        slot.y)
    end
    slot.sprite:setOpacity(isPreview and 150 or 255)
    self._teamLayer:addChild(slot.sprite, 1)
end

function SelectLayer:updateTeam()
    for i = 1, self.teamSize do self:showInSlot(i, self.picks[i]) end

    local slot = self.teamSlots[self.activeSlot]
    self._slotFrame:setVisible(slot ~= nil)
    if slot then self._slotFrame:setPosition(slot.x, slot.y) end

    local prompt = 'Ready! Tap Start, or a slot to change it'
    if self.activeSlot == 1 then
        prompt = 'Pick your fighter'
    elseif self.activeSlot then
        prompt = 'Pick teammate ' .. (self.activeSlot - 1) .. ' of ' ..
                     (self.teamSize - 1)
    end
    if self._prompt then self._prompt:removeFromParent() end
    self._prompt = newText(prompt, 16, COLOR_HINT, self._promptX,
                           display.height - 7, 0.5)
    self:addChild(self._prompt, 4)
    self:updateTeamGuide()
end

-- Put a pick in the current slot and go on to the next open one.
function SelectLayer:fillSlot(name)
    self.picks[self.activeSlot] = name
    self.activeSlot = nil
    for i = 1, self.teamSize do
        if not self.picks[i] then
            self.activeSlot = i
            break
        end
    end
    self:updateTeam()
end

-- Tapping a slot opens it again, so a pick can be changed.
function SelectLayer:onSlotClick(index)
    audio.playSound(ns.menu.SELECT_SOUND)
    local name = self.picks[index]
    for _, btn in ipairs(self.selectButtons) do
        btn._clickTime = 0
        if btn._charName == name then btn:setPicked(false) end
    end
    self.picks[index] = nil
    self.activeSlot = index
    self:updateTeam()
end

-- Open and random slots stay unset; the game fills those itself.
function SelectLayer:startGame()
    local setters = {
        self.setSelectHero, self.setCom1Select, self.setCom2Select,
        self.setCom3Select
    }
    for i = 1, self.teamSize do
        local name = self.picks[i]
        if name and name ~= RANDOM then setters[i](self, name) end
    end
    self:onGameStart()
end

function SelectLayer:updateTeamGuide()
    local layer = self._guideLayer
    if not layer then return end
    layer:removeAllChildrenWithCleanup(true)
    self._guideMenuItems[true]:setVisible(not self._guideHidden)
    self._guideMenuItems[false]:setVisible(self._guideHidden)
    if self._guideHidden then return end

    local covered, picks = {}, 0
    for i = 1, self.teamSize do
        local name = self.picks[i]
        if name and name ~= RANDOM then
            local info = roleOf(name)
            picks = picks + 1
            if info.primary then covered[info.primary] = true end
            if info.secondary then covered[info.secondary] = true end
        end
    end

    local x, top = self._guideX, TEAM_Y + TEAM_H
    -- Four slots on a narrow phone leave less room beside the Hide button.
    local title = self._guideWidth > 145 and 'Roles covered (optional)' or
                      'Optional'
    layer:addChild(newText(title, 11, COLOR_SOFT, x, top - 5))
    local step = math.min(16, self._guideWidth / #roles.order)
    for i, role in ipairs(roles.order) do
        local icon = 'role_' .. role
        if not covered[role] then icon = icon .. '_off' end
        layer:addChild(newImage(icon .. '.png', x + 5.5 + (i - 1) * step,
                                top - 26))
    end

    local hint = 'Any team works'
    if picks > 0 and not covered.Frontliner then
        hint = 'No frontliner yet'
    elseif picks > 0 and not covered.Support then
        hint = 'No team support yet'
    end
    layer:addChild(newText(hint, 11, COLOR_HINT, x, top - 33))
end

function SelectLayer:onSkillMenuButtonClick()
    local scene = CCScene:create()
    local skillLayer = SkillLayer:create(self)
    scene:addChild(skillLayer)

    director.pushScene(scene)
end

-- First tap previews a fighter, second tap picks it.
function SelectLayer:setSelected(btn, isPick)
    self:moveMarker(btn)
    self.selectHero = btn._charName
    self:showFighter(btn._charName)

    if isPick then
        self:fillSlot(btn._charName)
    elseif self.activeSlot then
        self:showInSlot(self.activeSlot, btn._charName, true)
    end
end

function backToStartMenu()
    log('back to main menu')

    _G.mode = nil
    audio.playSound('Audio/Menu/cancel.ogg')
    local menuScene = CCScene:create()
    local menuLayer = StartMenu:create()

    hook.registerInitHandlerOnly(menuLayer)
    menuScene:addChild(menuLayer)
    director.replaceSceneWithFade(menuScene, 1)
end
