--
-- GameScene
--
local gameScene = GameScene

function GameScene:init()
    log('Initial GameScene...')

    self.cheats = 0
    self.pushMenu = nil
    self.logoMenu = nil
    self.introLayer = nil

    if not save.getBool('isHavingSave') then
        save.bool('isHavingSave', true)
        save.bool('isBGM', true)
        save.bool('isVoice', true)
        save.flush()
    end

    self.introLayer = display.newLayer()

    local logoImage = display.newSprite('zakume.png', display.width / 2,
                                        display.height / 2)

    local seq = transition.sequence({
        CCFadeIn:create(1.25), CCFadeOut:create(1.25),
        CCCallFunc:create(handler(self, GameScene.onLogo))
    })
    logoImage:runAction(seq)

    self.introLayer:addChild(logoImage)
    self:addChild(self.introLayer)

    _G.platform = GameScene:getPlatform()
    log('platform: ' .. _G.platform)
end

-- The village at dusk with the sun behind the title, lanterns and rising sparks
function GameScene:addScenery()
    tools.addSprites('MenuUI.plist')
    local width, height = display.width, display.height

    local bg = display.newSprite('MenuBG.png', display.cx, display.cy)
    bg:getTexture():setAliasTexParameters()
    bg:setScale(math.max(1, width / bg:getContentSize().width))
    bg:runAction(CCFadeIn:create(1.2))
    self.introLayer:addChild(bg, -5)

    local sun = display.newSprite('MenuSun.png', display.cx, height - 132)
    sun:getTexture():setAliasTexParameters()
    sun:setOpacity(0)
    sun:runAction(transition.sequence({
        CCDelayTime:create(0.4), CCFadeIn:create(1.2)
    }))
    self.introLayer:addChild(sun, -4)

    for _, side in ipairs({-1, 1}) do
        local x = display.cx + side * math.min(218, width / 2 - 30)
        local lantern = display.newSprite('#menu_lantern.png', x, height + 2)
        lantern:setScale(1 / 3)
        lantern:setAnchorPoint(CCPoint(0.5, 1))
        lantern:setRotation(-3 * side)
        lantern:runAction(CCFadeIn:create(1.2))
        lantern:runAction(CCRepeatForever:create(
                              transition.sequence({
                CCEaseSineInOut:create(CCRotateTo:create(1.8, 3 * side)),
                CCEaseSineInOut:create(CCRotateTo:create(1.8, -3 * side))
            })))
        self.introLayer:addChild(lantern, -3)
    end

    for i = 1, 16 do
        local spark = display.newSprite('#menu_dot.png')
        spark:setScale((i % 3 == 0 and 2 or 1.3) / 12)
        spark:setColor(i % 2 == 0 and ccc3(255, 196, 96) or ccc3(255, 132, 64))
        spark:setOpacity(0)
        local x, time = (i - 0.5) * width / 16, 5 + (i * 7) % 5
        local rise = CCMoveTo:create(time, CCPoint(x + (i % 5 - 2) * 14,
                                                   150 + (i * 53) % 110))
        local glow = transition.sequence({
            CCFadeTo:create(time * 0.3, 220), CCFadeTo:create(time * 0.7, 0)
        })
        spark:setPosition(x, 40)
        spark:runAction(CCRepeatForever:create(
                            transition.sequence({
                CCPlace:create(CCPoint(x, 40)),
                CCSpawn:createWithTwoActions(rise, glow),
                CCDelayTime:create((i * 3) % 4 * 0.5)
            })))
        self.introLayer:addChild(spark, -2)
    end
end

function GameScene:onLogo()
    self:addScenery()

    local logo_btn = ui.newImageMenuItem({
        image = 'logo.png',
        listener = handler(self, GameScene.onLogoClick)
    })
    logo_btn:setAnchorPoint(0.5, 0.5)

    self.logoMenu = ui.newMenu({logo_btn})
    self.logoMenu:setPosition(display.width / 2, display.height -
                                  logo_btn:getContentSize().height / 2)
    self.introLayer:addChild(self.logoMenu)

    -- The second line of the title
    local ribbon = display.newSprite('#menu_ribbon.png', display.cx, 70)
    ribbon:setScale(1 / 3)
    ribbon:setCascadeOpacityEnabled(true)
    local version = CCLabelBMFont:create("Arbi's Version", 'Fonts/ink.fnt')
    version:setScale(1.25)
    version:setColor(ccc3(44, 30, 28))
    version:setPosition(ribbon:getContentSize().width / 2,
                        ribbon:getContentSize().height / 2)
    ribbon:addChild(version)
    ribbon:setOpacity(0)
    ribbon:runAction(transition.sequence({
        CCDelayTime:create(0.8), CCFadeIn:create(0.7)
    }))
    self.introLayer:addChild(ribbon, 4)

    audio.playSound(ns.menu.MENU_INTRO)

    local seq = transition.sequence({
        CCFadeIn:create(1.5),
        CCCallFunc:create(
            function() return audio.playSound(ns.menu.MENU_INTRO2) end),
        CCDelayTime:create(2.0),
        CCCallFunc:create(handler(self, GameScene.onFinish))
    })
    logo_btn:runAction(seq)
end

function GameScene:onLogoClick()
    self.cheats = self.cheats + 1

    if self.cheats == 7 then
        audio.stopAllSounds()
        self.logoMenu:removeFromParent()

        local logo_btn = ui.newImageMenuItem({
            image = 'logo2.png',
            listener = handler(self, GameScene.onLogoClick)
        })
        logo_btn:setAnchorPoint(0.5, 0.5)

        self.logoMenu = ui.newMenu({logo_btn})
        self.logoMenu:setPosition(display.width / 2, display.height -
                                      logo_btn:getContentSize().height / 2)
        self.introLayer:addChild(self.logoMenu, 3)

        self:onFinish()
    elseif self.cheats >= 7 then
        audio.stopAllSounds()
        audio.stopMusic(true)
        audio.playSound(ns.menu.LOGO_CLICK)
    end
end

function GameScene:onFinish()
    if not self.pushMenu then
        audio.playMusic(ns.music.INTRO_MUSIC, true)

        local function face(pressed)
            local bg = display.newSprite('#menu_tap.png')
            local label = CCLabelBMFont:create('Tap to start',
                                               'Fonts/pixel.fnt')
            label:setScale(1.7)
            label:setColor(ccc3(255, 224, 130))
            label:setPosition(bg:getContentSize().width / 2,
                              bg:getContentSize().height / 2)
            bg:addChild(label)
            if pressed then bg:setColor(ccc3(190, 176, 160)) end
            return bg
        end
        local btm_btn = ui.newImageMenuItem({
            image = face(false),
            imageSelected = face(true),
            listener = handler(self, GameScene.onPush)
        })
        btm_btn:setScale(1 / 3)
        self.pushMenu = ui.newMenu({btm_btn})
        self.pushMenu:setPosition(display.width / 2, 35)
        self.introLayer:addChild(self.pushMenu, 5)

        btm_btn:runAction(CCRepeatForever:create(
                              transition.sequence({
                CCEaseSineInOut:create(CCScaleTo:create(0.8, 1.06 / 3)),
                CCEaseSineInOut:create(CCScaleTo:create(0.8, 1 / 3))
            })))
    end
end

function GameScene:onPush()
    tools.initSqliteDB()

    audio.stopMusic(true)
    -- Play sound and delayed change scene
    -- Cleanup audio engine in StartMenu
    audio.playSound(ns.menu.CONFIRM)

    local menuScene = CCScene:create()
    local menuLayer = StartMenu:create()
    menuLayer:setCheats(self.cheats)
    menuScene:addChild(menuLayer)

    -- for auto call c++ layer StartMenu::init after lua called
    hook.registerInitHandlerOnly(menuLayer)

    director.replaceSceneWithFade(menuScene, 1.0)
end
