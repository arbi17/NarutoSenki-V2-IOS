--
-- SelectLayer
--
local transformList = {
    ['Naruto'] = 'SageNaruto',
    ['SageNaruto'] = 'RikudoNaruto',
    ['Jiraiya'] = 'SageJiraiya',
    ['Sasuke'] = 'ImmortalSasuke',
    ['Pain'] = 'Nagato'
}

local useFull2ImageList = {
    'Hinata', 'Sakura', 'Ino', 'Tsunade', 'Tenten', 'Konan', 'Karin'
}

local MenuUI = require 'ui.MenuUI'

-- The window with the fighter, in screen units
local WINDOW_W, WINDOW_H = 234, 252

-- MenuWindow.png holds 1 pixel per screen unit
local function newWindowPart(frame, x, y)
    local sprite = display.newSprite('#' .. frame, x, y)
    sprite:getTexture():setAliasTexParameters()
    return sprite
end

SkillLayer = class('SkillLayer', function() return display.newLayer() end)

function SkillLayer:ctor(selectLayer)
    self._selectLayer = selectLayer
    self._skillExplain = nil

    self._buyLayer = nil
    self._buyType = SelectButton.Type.Menu
    self._fengSprite = nil
    self._fengSprite2 = nil
    self._autoMove = true

    self.coinLabel = nil
    self._heroFull = nil
    self.changemenu = nil
    self.skillGroup = nil
    self.bgSprite = nil
    self.bonds = nil

    self:init()
    self:initInterface()
end

function SkillLayer:create(selectLayer) return SkillLayer.new(selectLayer) end

function SkillLayer:init()
    log('Initial SkillLayer')

    tools.addSprites('MenuUI.plist', 'MenuWindow.plist')
    MenuUI.addBackground(self)
    MenuUI.addTitle(self, 'Skills')

    local menu = ui.newMenu({
        MenuUI.backButton(handler(self, SkillLayer.onCancel))
    })
    menu:setPosition(0, 0)
    self:addChild(menu, 5)

    return true
end

function SkillLayer:initInterface()
    if self._selectLayer then self.selectHero = self._selectLayer.selectHero end

    local winNum = tools.readWinNumFromSQL(self.selectHero)

    local rank, sunColor = 'C', ccc3(122, 150, 84)
    if winNum >= 300 then
        rank, sunColor = 'SSS', ccc3(70, 46, 84)
    elseif winNum >= 200 then
        rank, sunColor = 'SS', ccc3(134, 72, 150)
    elseif winNum >= 100 then
        rank, sunColor = 'S', ccc3(206, 52, 40)
    elseif winNum >= 50 then
        rank, sunColor = 'A', ccc3(222, 138, 48)
    elseif winNum >= 25 then
        rank, sunColor = 'B', ccc3(62, 112, 170)
    end
    local isBlink = winNum >= 100

    -- Only its position and size are used, by everything placed in the window
    local skill_bg = display.newNode()
    skill_bg:setContentSize(CCSize(WINDOW_W, WINDOW_H))
    skill_bg:setPosition(display.cx, display.cy)
    self:addChild(skill_bg, 2)
    self.bgSprite = skill_bg

    -- Paper with a sun in the color of the rank
    self:addChild(newWindowPart('menu_window.png', display.cx, display.cy), 2)
    local sun = newWindowPart('menu_disc.png', display.cx + 30, display.cy + 26)
    sun:setColor(sunColor)
    self:addChild(sun, 3)

    self:trySetCharacterChangeButton(self.selectHero)

    -- Coins. From 80,000 up to 99,999 the coin fills with gold.
    local coinsNum = tools.readCoinFromSQL()
    local coinX, coinY = display.cx + WINDOW_W / 2 - 40, display.cy + 88
    self:addChild(MenuUI.image('menu_purse.png', coinX, coinY), 9)
    self:addChild(MenuUI.image('menu_coin_off.png', coinX - 22, coinY), 15)
    self.coinLabel = MenuUI.text(tostring(coinsNum), 13, MenuUI.GOLD,
                                 coinX + 9, coinY)
    self:addChild(self.coinLabel, 15)

    local bonds = display.newProgressTimer(display.newSprite('#menu_coin.png'),
                                           display.PROGRESS_TIMER_BAR)
    self.bonds = bonds
    bonds:setScale(MenuUI.UNIT)
    bonds:setMidpoint(CCPoint(0, 0))
    bonds:setBarChangeRate(CCPoint(0, 1))
    if coinsNum >= 99999 then
        bonds:setPercentage(100)
    elseif coinsNum >= 80000 then
        bonds:setPercentage(coinsNum / 1000)
    end
    bonds:setPosition(coinX - 22, coinY)
    self:addChild(bonds, 20)

    local imgPath
    if table.has(useFull2ImageList, self.selectHero) and winNum >= 100 then
        imgPath = '#' .. self.selectHero .. '_full2.png'
    else
        imgPath = '#' .. self.selectHero .. '_full.png'
    end
    self._heroFull = display.newSprite(imgPath)
    self._heroFull:setAnchorPoint(0.5, 0)
    self._heroFull:setPosition(display.cx, display.cy -
                                   skill_bg:getContentSize().height / 2 + 23)
    self:addChild(self._heroFull, 5)

    if isBlink then
        local blink = display.newSprite('#skill_blink6.png', display.cx,
                                        display.cy)
        self:addChild(blink, 9)

        local tempArray = CCArray:create()

        for i = 1, 6 do
            local frame = display.newSpriteFrame('skill_blink' .. i .. '.png')
            tempArray:addObject(frame)
        end

        local tempAnimation = CCAnimation:createWithSpriteFrames(tempArray, 0.1)

        blink:runAction(CCRepeatForever:create(
                            transition.sequence({
                CCAnimate:create(tempAnimation), CCDelayTime:create(2.0)
            })))
    end

    self:addChild(newWindowPart('menu_frame.png', display.cx, display.cy), 10)

    local left, right = display.cx - WINDOW_W / 2, display.cx + WINDOW_W / 2
    self:addChild(MenuUI.text('Rank ' .. rank, 17, MenuUI.GOLD, left + 10,
                              display.cy + 112, 0), 11)

    local recordTime = tools.readRecordTimeFromSQL(self.selectHero)
    if recordTime == '' then recordTime = '00:00:00' end
    local detailY = display.cy - WINDOW_H / 2 + 86
    for _, detail in ipairs({
        {x = left + 57, icon = 'menu_icon_time.png', text = recordTime},
        {
            x = right - 57,
            icon = 'menu_icon_bond.png',
            text = winNum .. ' bonds'
        }
    }) do
        self:addChild(MenuUI.image('menu_slip.png', detail.x, detailY), 5)
        self:addChild(MenuUI.image(detail.icon, detail.x - 37, detailY), 6)
        self:addChild(MenuUI.text(detail.text, 14, MenuUI.INK, detail.x + 9,
                                  detailY, 0.5, true), 6)
    end

    self:updateSkillGroup()
    self:scheduleUpdateWithPriorityLua(handler(self, SkillLayer.update), 0)
end

function SkillLayer:onChangeBtn()
    audio.playSound('Audio/Menu/chang_btn.ogg')
    self.skillGroup:removeFromParent()
    self.changemenu:removeFromParent()

    local selectedHeroName = transformList[self.selectHero]
    if selectedHeroName then self.selectHero = selectedHeroName end
    self:trySetCharacterChangeButton(selectedHeroName, 2)

    self._heroFull:setDisplayFrame(display.newSpriteFrame(self.selectHero ..
                                                              '_full.png'))
    self:updateSkillGroup()
end

function SkillLayer:updateSkillGroup()
    self.skillGroup = TouchGroup:create()

    for i = 1, 5 do
        -- SkillIcons.png holds 3 pixels per screen unit
        local icon = 'HD_' .. self.selectHero .. '_skill' .. i .. '.png'
        local isHD = CCSpriteFrameCache:sharedSpriteFrameCache()
                         :spriteFrameByName(icon) ~= nil
        if not isHD then icon = self.selectHero .. '_skill' .. i .. '.png' end
        local skill_btn = SelectButton:create(icon)
        if isHD then skill_btn:setScale(1 / 3) end

        if i == 4 then
            skill_btn._isUnlock = true
        elseif i == 5 then
            skill_btn._isCanBuy2 = false
            skill_btn._isUnlock = true
        end

        skill_btn:setPosition(CCPoint((i - 1) * 46, 0))
        skill_btn._btnType = i + 2

        skill_btn._selectLayer = self._selectLayer
        skill_btn._skillLayer = self
        self.skillGroup:addWidget(skill_btn)
    end

    self.skillGroup:setPosition(self.bgSprite:getPositionX() -
                                    self.bgSprite:getContentSize().width / 2 + 2,
                                60)
    self:addChild(self.skillGroup, 500)
end

function SkillLayer:setSkillExplain(buttonType)
    audio.playSound('Audio/Menu/select.ogg')
    if self._skillExplain then self._skillExplain:removeFromParent() end

    local imgPath
    if buttonType == SelectButton.Type.Unlock1 then
        imgPath = 'fenglabel.png'
    elseif buttonType == SelectButton.Type.Unlock2 then
        imgPath = 'fenglabel2.png'
    else
        imgPath = self.selectHero .. '_label' .. (buttonType - 2) .. '.png'
    end

    local clipper = CCClippingNode:create()
    local stencil = display.newSprite('#clipperMask.png')
    stencil:setAnchorPoint(0, 0)
    -- Ends at the inner edges of the frame
    stencil:setPositionX(3)
    stencil:setScaleX((WINDOW_W - 6) / stencil:getContentSize().width)
    clipper:setStencil(stencil)

    self._skillExplain = display.newSprite('#' .. imgPath)
    self._skillExplain:setAnchorPoint(0, 0)
    self._skillExplain:setPositionX(10)

    clipper:setPosition(display.cx - self.bgSprite:getContentSize().width / 2 +
                            2, display.cy -
                            self.bgSprite:getContentSize().height / 2 + 4)
    clipper:addChild(self._skillExplain)

    self:addChild(clipper, 600)
end

function SkillLayer:update(dt)
    if not self._skillExplain or not self._autoMove then return end

    local lableX = self._skillExplain:getContentSize().width

    if self._skillExplain:getPositionX() >= -lableX then
        self._skillExplain:setPositionX(self._skillExplain:getPositionX() - 0.6)
    else
        self._skillExplain:setPositionX(320)
    end
end

function SkillLayer:onCancel()
    self._skillExplain = nil
    self._buyLayer = nil
    self._fengSprite = nil
    self._fengSprite2 = nil

    self:removeFromParent()
    audio.playSound('Audio/Menu/cancel.ogg')

    director.popScene()
end

function SkillLayer:trySetCharacterChangeButton(name, level)
    if not level then level = 1 end
    if not name or level < 1 then return end

    if transformList[name] ~= nil then
        local change_bt = MenuUI.button('menu_awaken.png', nil, level == 1 and
                                            'Awaken' or 'Awaken ' .. level, 14,
                                        38, 11, 0, 0, handler(self,
                                                              SkillLayer.onChangeBtn))
        self.changemenu = ui.newMenu({change_bt})
        self.changemenu:setPosition(display.cx, display.cy - WINDOW_H / 2 + 116)
        change_bt:runAction(CCRepeatForever:create(
                                transition.sequence({
                CCEaseSineInOut:create(CCScaleTo:create(0.8, 1.08 / 3)),
                CCEaseSineInOut:create(CCScaleTo:create(0.8, 1 / 3))
            })))
        self:addChild(self.changemenu, 15)
    end
end
