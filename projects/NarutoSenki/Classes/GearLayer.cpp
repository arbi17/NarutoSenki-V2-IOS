#include "GearLayer.h"
#include "GameLayer.h"
#include "HudLayer.h"
#include "Core/Hero.hpp"
#include "UI/Battle/BattleWindow.hpp"
#include <sstream>

// In the order of GearType
static constexpr const char *kGearTexts[][2] = {
	{"Swift Shoes", "Briefly move faster and turn invisible for 3s."},
	{"Chakra Bracer", "Gain 25% extra chakra."},
	{"Chakra Shuriken", "Each enemy you hit gives 15% bonus chakra. Works on Guardians."},
	{"Ninja Trap", "Sets a kunai trap that knocks down and damages enemies."},
	{"Food Pill", "Normal attacks break guard and deal more damage."},
	{"Jutsu Scroll", "Shorter skill cooldowns. Higher critical chance and damage on all attacks."},
	{"Substitution", "Recover from a hit at once and turn invisible for 1.5s."},
	{"Special Rice Ball", "Ramen restores more HP."},
	{"Chain Armor", "Adds 6000 max HP. Take 25% less damage."},
};

/*----------------------
init GearButton ;
----------------------*/

bool GearButton::init(const char *szImage)
{
	RETURN_FALSE_IF(!Sprite::init());

	if (!is_same(szImage, ""))
		initWithSpriteFrameName(szImage);

	setAnchorPoint(Vec2(0, 0));

	return true;
}

void GearButton::onEnter()
{
	Sprite::onEnter();
	Director::sharedDirector()->getTouchDispatcher()->addTargetedDelegate(this, -1, true);
}

void GearButton::onExit()
{
	Sprite::onExit();
	Director::sharedDirector()->getTouchDispatcher()->removeDelegate(this);
}

CCRect GearButton::getRect()
{
	CCSize size = getContentSize();
	return CCRect(0, 0, size.width, size.height);
}

bool GearButton::containsTouchLocation(Touch *touch)
{
	return getRect().containsPoint(convertTouchToNodeSpace(touch));
}

void GearButton::setBtnType(GearType type, GearButtonType btnType, bool isBuyed)
{
	_gearType = type;
	_btnType = btnType;

	if (_btnType == GearButtonType::Buy)
	{
		Sprite *gearIcon = Sprite::createWithSpriteFrameName(format("gear_{:02d}.png", (int)_gearType).c_str());
		gearIcon->setPosition(Vec2(20, 30));
		addChild(gearIcon);
	}
	else
	{
		Sprite *gearIcon = Sprite::createWithSpriteFrameName(format("gear_{:02d}.png", (int)_gearType).c_str());
		gearIcon->setScale(0.75f);
		addChild(gearIcon);
	}

	if (isBuyed)
	{
		_isBuyed = true;
		soIcon = BattleWindow::board("window_sold.png", "Sold out", 11, BattleUI::kText);
		soIcon->setPosition(Vec2(getContentSize().width / 2, 30));
		addChild(soIcon);
	}
}

GearType GearButton::getBtnType()
{
	return _gearType;
}

void GearButton::click()
{
	if (_delegate->currentGear != _gearType && UserDefault::sharedUserDefault()->getBoolForKey("isVoice"))
	{
		SimpleAudioEngine::sharedEngine()->playEffect("Audio/Menu/select.ogg");
	}

	if (!_isBuyed)
	{
		_delegate->currentGear = _gearType;
	}

	_delegate->showDetail(_gearType);
}

bool GearButton::ccTouchBegan(Touch *touch, Event *event)
{
	// touch area
	if (!containsTouchLocation(touch) || soIcon)
	{
		return false;
	}
	else
	{
		return true;
	}
}

void GearButton::ccTouchMoved(Touch *touch, Event *event)
{
	// touch area
}

void GearButton::ccTouchEnded(Touch *touch, Event *event)
{
	click();
}

void GearButton::playSound()
{
}

GearButton *GearButton::create(const char *szImage)
{
	GearButton *mb = new GearButton();
	if (mb && mb->init(szImage))
	{
		mb->autorelease();
		return mb;
	}
	else
	{
		delete mb;
		return nullptr;
	}
}

bool ScrewLayer::init()
{
	RETURN_FALSE_IF(!Layer::init());

	return true;
}

void ScrewLayer::onEnter()
{
	Layer::onEnter();
	Director::sharedDirector()->getTouchDispatcher()->addTargetedDelegate(this, 0, true);
}

void ScrewLayer::onExit()
{
	Layer::onExit();
	Director::sharedDirector()->getTouchDispatcher()->removeDelegate(this);
}

bool ScrewLayer::ccTouchBegan(Touch *touch, Event *event)
{
	prePosY = 0;
	return true;
}

void ScrewLayer::ccTouchMoved(Touch *touch, Event *event)
{
	// touch area
	Vec2 curPoint = touch->getLocation();
	if (prePosY == 0)
	{
		prePosY = curPoint.y;
	}
	else
	{
		float distanceY = curPoint.y - prePosY;
		if (getPositionY() < totalRow * 74 || distanceY < 0)
		{
			setPositionY(getPositionY() + distanceY);
		}

		if ((screwBar->getPositionY() > 90 || distanceY < 0) && screwBar->getPositionY() <= 122)
		{
			screwBar->setPositionY(screwBar->getPositionY() - distanceY);
		}

		if (screwBar->getPositionY() > 122)
		{
			screwBar->setPositionY(122);
		}

		if (screwBar->getPositionY() < 90)
		{
			screwBar->setPositionY(90);
		}

		prePosY = curPoint.y;
	}
};

void ScrewLayer::ccTouchEnded(Touch *touch, Event *event)
{
	prePosY = 0;
	// CCLOG("%f",getPositionY());
	// CCLOG("Height:%f",getContentSize().height);

	if (getPositionY() > totalRow * 74 - 74)
	{
		setPositionY(totalRow * 65);
	}

	if (getPositionY() < 76)
	{
		setPositionY(76);
	}

	if (screwBar->getPositionY() > 122)
	{
		screwBar->setPositionY(122);
	}

	if (screwBar->getPositionY() < 90)
	{
		screwBar->setPositionY(90);
	}
}

GearLayer::GearLayer()
{
}

GearLayer::~GearLayer()
{
	getGameLayer()->_isGear = false;
}

bool GearLayer::init(RenderTexture *snapshoot)
{
	RETURN_FALSE_IF(!Layer::init());

	SimpleAudioEngine::sharedEngine()->stopAllEffects();

	Texture2D *bgTexture = snapshoot->getSprite()->getTexture();
	Sprite *bg = Sprite::createWithTexture(bgTexture);
	bg->setAnchorPoint(Vec2(0, 0));
	bg->setFlipY(true);
	addChild(bg, 0);

	Layer *blend = LayerColor::create(ccc4(0, 0, 0, 150), winSize.width, winSize.height);
	addChild(blend, 1);

	BattleWindow::load();
	auto items = TextureCache::sharedTextureCache()->textureForKey("Gears.png");
	if (items) // as sharp as on the battle screen
		items->setAliasTexParameters();

	Layer *gears_layer = Layer::create();

	gears_bg = Sprite::createWithSpriteFrameName("window_shop.png");
	gears_bg->setPosition(Vec2(winSize.width / 2, winSize.height / 2 - 12));
	gears_layer->addChild(gears_bg, 1);

	const float left = gears_bg->getPositionX() - gears_bg->getContentSize().width / 2;
	const float top = gears_bg->getPositionY() + gears_bg->getContentSize().height / 2;
	gears_layer->addChild(BattleUI::ink("Equipment", left + 84, top - 23, 24), 2);

	coinLabel = BattleUI::label("0", left + 131, top - 197.5f, 15, BattleUI::kGold, 0);
	gears_layer->addChild(coinLabel, 2);

	addChild(gears_layer, 10);

	ClippingNode *clipper = ClippingNode::create();
	Node *stencil = Sprite::createWithSpriteFrameName("screwMask.png");
	stencil->setAnchorPoint(Vec2(0, 0));
	clipper->setStencil(stencil);

	_screwLayer = ScrewLayer::create();
	_screwLayer->setAnchorPoint(Vec2(0, 0));
	_screwLayer->setPositionY(76);
	_screwLayer->gearNum = 9;

	_screwLayer->screwBar = Sprite::createWithSpriteFrameName("window_slider.png");
	_screwLayer->screwBar->setAnchorPoint(Vec2(0.5f, 0));
	_screwLayer->screwBar->setPosition(Vec2(gears_bg->getPositionX() + 25, 126));
	addChild(_screwLayer->screwBar, 600);

	gearDetail = Node::create();
	gearDetail->setPosition(Vec2(gears_bg->getPositionX() + gears_bg->getContentSize().width / 2 - 53, 210));
	addChild(gearDetail, 600);

	gearBigIcon = Sprite::createWithSpriteFrameName("gear_00.png");
	gearBigIcon->setAnchorPoint(Vec2(0.5f, 0));
	gearBigIcon->setPosition(Vec2(gearDetail->getPositionX(), 86));
	addChild(gearBigIcon, 600);

	MenuItem *buy_btn = BattleWindow::button("window_buy.png", "Buy", 16, this, menu_selector(GearLayer::onGearBuy));
	Menu *gearMenu = Menu::create(buy_btn, nullptr);
	gearMenu->setPosition(Vec2(gears_bg->getPositionX() + 78, 65));
	addChild(gearMenu, 600);
	clipper->setPosition(Vec2(gears_bg->getPositionX() - gears_bg->getContentSize().width / 2 + 4, 85));
	clipper->addChild(_screwLayer);
	addChild(clipper, 600);

	auto pressed = Sprite::createWithSpriteFrameName("window_close.png");
	pressed->setColor(BattleWindow::kPressed);
	MenuItem *btm_btn = MenuItemSprite::create(Sprite::createWithSpriteFrameName("window_close.png"), pressed,
											   this, menu_selector(GearLayer::onResume));
	Menu *overMenu = Menu::create(btm_btn, nullptr);
	overMenu->setPosition(Vec2(winSize.width / 2 + gears_bg->getContentSize().width / 2 - 12, winSize.height / 2 + gears_bg->getContentSize().height / 2 - 20));
	addChild(overMenu, 600);

	return true;
}

// The item's name, what it does and its picture, and a gold frame on the item that Buy would take
void GearLayer::showDetail(GearType type)
{
	auto &text = kGearTexts[(int)type];
	gearDetail->removeAllChildren();
	gearDetail->addChild(BattleUI::ink(text[0], 0, -8, 14, BattleUI::kEnemy));

	// Start a new line when the next word would leave the column
	CCLabelBMFont *line = nullptr;
	string written, word;
	std::istringstream words(text[1]);
	for (float y = -24; words >> word;)
	{
		const string longer = written.empty() ? word : written + " " + word;
		if (line)
			line->setString(longer.c_str());
		if (!line || line->getContentSize().width * line->getScale() > 80)
		{
			if (line)
			{
				line->setString(written.c_str());
				y -= 11;
			}
			line = BattleUI::ink(word, 0, y, 12);
			gearDetail->addChild(line);
			written = word;
		}
		else
			written = longer;
	}

	gearBigIcon->setDisplayFrame(getSpriteFrame("gear_{:02d}.png", (int)type));

	for (auto btn : _screwLayer->getGearBtnArray())
		btn->setDisplayFrame(getSpriteFrame(btn->getBtnType() == currentGear ? "window_cell_chosen.png" : "window_cell.png"));
}

void GearLayer::confirmPurchase()
{
	// this function for keyboard buy event
	onGearBuy(nullptr);
	// refresh HUB
	getGameLayer()->getHudLayer()->updateGears();
}

void GearLayer::onResume(Ref *sender)
{
	getGameLayer()->getHudLayer()->updateGears();
	Director::sharedDirector()->popScene();

	getGameLayer()->_isGear = false;
}

void GearLayer::onGearBuy(Ref *sender)
{
	if (UserDefault::sharedUserDefault()->getBoolForKey("isVoice"))
	{
		SimpleAudioEngine::sharedEngine()->playEffect("Audio/Menu/confirm.ogg");
	}

	if (getGameLayer()->currentPlayer->setGear(currentGear))
	{
		updatePlayerGear();
	}
}

void GearLayer::updatePlayerGear()
{
	if (getGameLayer()->currentPlayer->getGearArray().size() > 0)
	{
		if (currentGear_layer != nullptr)
			currentGear_layer->removeFromParent();
		currentGear_layer = Layer::create();
		currentGear_layer->setAnchorPoint(Vec2(0, 0));
		int i = 0;
		for (auto gear : getGameLayer()->currentPlayer->getGearArray())
		{
			GearButton *btn = GearButton::create("");
			btn->setBtnType(gear, GearButtonType::Sell, false);
			btn->setPositionX(13 + i * 34);
			btn->setDelegate(this);
			currentGear_layer->addChild(btn);
			i++;
		}
		currentGear_layer->setPosition(Vec2(gears_bg->getPositionX() - gears_bg->getContentSize().width / 2 + 8, 64));
		addChild(currentGear_layer, 800);
	}

	coinLabel->setString(to_cstr(getGameLayer()->currentPlayer->getCoin()));
	updateGearList();
}

void GearLayer::updateGearList()
{
	auto &gearBtns = _screwLayer->getGearBtnArray();
	if (!gearBtns.empty())
	{
		for (auto btn : gearBtns)
			btn->removeFromParent();
		gearBtns.clear();
	}

	currentGear = GearType::None;
	_screwLayer->totalRow = 3;
	for (uint8_t i = 0; i < _screwLayer->gearNum; i++)
	{
		int row = floor(i / 3.0f);
		int column = abs(3 * row - i);

		GearButton *btn = GearButton::create("window_cell.png");
		btn->addChild(BattleUI::ink(column >= 1 ? "1000" : "500", 20.5f, 8, 13));

		bool isBuyed = false;
		for (auto gear : getGameLayer()->currentPlayer->getGearArray())
		{
			if (static_cast<uint32_t>(gear) == i)
				isBuyed = true;
		}

		if (currentGear == GearType::None && !isBuyed)
		{
			currentGear = GearType(i);
		}

		btn->setPosition(Vec2(6 + column * 46, -row * 60));
		btn->setAnchorPoint(Vec2(0, 0));
		btn->setBtnType(GearType(i), GearButtonType::Buy, isBuyed);
		btn->setDelegate(this);

		gearBtns.push_back(btn);
		_screwLayer->addChild(btn);
	}

	if (currentGear != GearType::None)
		showDetail(currentGear);
}

GearLayer *GearLayer::create(RenderTexture *snapshoot)
{
	GearLayer *grl = new GearLayer();
	if (grl && grl->init(snapshoot))
	{
		grl->autorelease();
		return grl;
	}
	else
	{
		delete grl;
		return nullptr;
	}
}
