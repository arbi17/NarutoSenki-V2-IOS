#include "ActionButton.h"
#include "CharacterBase.h"
#include "HudLayer.h"
#include "UI/Battle/BattleUI.hpp"

ActionButton::ActionButton()
{
	_isDoubleSkill = false;
	_freezeAction = nullptr;
	markSprite = nullptr;
	ougismarkSprite = nullptr;
	_clickTime = 0;
	_clickNum = 0;
	_isMarkVisable = true;
	_isLock = false;
	_isColdChanged = false;
	_cost = nullptr;
	_gearType = GearType::None;
	cdLabel = nullptr;
	lockLabel1 = nullptr;
	lockLabel2 = nullptr;

	gearSign = nullptr;
}

bool ActionButton::init(const string &szImage)
{
	RETURN_FALSE_IF(!Sprite::init());

	initWithSpriteFrameName(szImage.c_str());
	setAnchorPoint(Vec2(0, 0));
	setIcon(szImage);

	return true;
}

void ActionButton::setIcon(const string &szImage)
{
	auto cache = SpriteFrameCache::sharedSpriteFrameCache();
	auto frame = cache->spriteFrameByName(szImage.c_str());
	if (frame == nullptr)
		return;
	// Keeps the size and touch area of the button
	setDisplayFrame(frame);
}

void ActionButton::addFrame()
{
	auto add = [this](const char *name, int zOrder)
	{
		auto frame = BattleUI::sprite(name);
		frame->setPosition(Vec2(getContentSize().width / 2, getContentSize().height / 2));
		addChild(frame, zOrder);
	};

	if (_abType == NAttack || _abType == GearBtn)
	{
		add(_abType == NAttack ? "battle_attack.png" : "battle_gear.png", -1);
		_isReplaced = true;
		return;
	}
	if (_abType == Item1 || _abType == GearItem)
		add("battle_plate.png", -1);
	add(_abType == OUGIS1 || _abType == OUGIS2 ? "battle_special.png" : "battle_ring.png", 1);
}

void ActionButton::draw()
{
	if (!_isReplaced)
		Sprite::draw();
}

void ActionButton::onEnter()
{
	Sprite::onEnter();
	Director::sharedDirector()->getTouchDispatcher()->addTargetedDelegate(this, -50, true);
}

void ActionButton::onExit()
{
	Sprite::onExit();
	Director::sharedDirector()->getTouchDispatcher()->removeDelegate(this);
}

CCRect ActionButton::getRect()
{
	CCSize size = getContentSize();
	return CCRect(0, 0, size.width, size.height);
}

bool ActionButton::containsTouchLocation(Touch *touch)
{
	return getRect().containsPoint(convertTouchToNodeSpace(touch));
}

bool ActionButton::ccTouchBegan(Touch *touch, Event *event)
{
	if (!containsTouchLocation(touch) || _delegate->_isAllButtonLocked)
	{
		return false;
	}

	// A skill tapped while an attack can't be canceled yet fires as soon as it can
	bool isSkill = _abType == SKILL1 || _abType == SKILL2 || _abType == SKILL3 || _abType == OUGIS1 || _abType == OUGIS2;
	if (isSkill && !_delegate->getSkillFinish() && getGameLayer()->currentPlayer->getState() == State::NATTACK)
	{
		_bufferTime = kInputBuffer;
		schedule(schedule_selector(ActionButton::retryClick));
		return true;
	}

	click();

	return true;
}

void ActionButton::retryClick(float dt)
{
	_bufferTime -= dt;
	bool isReady = _delegate->getSkillFinish();
	if (!isReady && _bufferTime > 0)
		return;

	unschedule(schedule_selector(ActionButton::retryClick));
	if (isReady && !_delegate->_isAllButtonLocked)
		click();
}

void ActionButton::ccTouchEnded(Touch *touch, Event *event)
{
	if (_abType == NAttack)
		_delegate->attackButtonRelease();
}

void ActionButton::click()
{
	if (_delegate && isCanClick())
	{
		if (!_isDoubleSkill)
		{
			beganAnimation();
		}

		if (!_delegate->_isAllButtonLocked)
		{
			if (_abType == GearItem)
			{
				_delegate->gearButtonClick(_gearType);
			}
			else
			{
				_delegate->attackButtonClick(_abType);
			}
		}
	}
}

bool ActionButton::isCanClick()
{
	// recorde current time sec format;

	// cc_timeval timeVal;
	// CCTime::gettimeofdayCocos2d(&timeVal, 0);
	// float currTime = timeVal.tv_sec + timeVal.tv_usec / 1000;

	if (_abType != NAttack)
	{
		if (_isDoubleSkill)
		{
			// double click solution
			if (_clickNum == 0 && _delegate->getSkillFinish() && getTimeCount() == 0 && !_delegate->ougisLayer)
			{
				return true;
			}
			else if (_clickNum == 1 && _delegate->getSkillFinish() && !_delegate->ougisLayer)
			{
				return true;
			}
		}
		else
		{
			// isSkillFinish consider the AttackAction is done or not to prevent the skill invalid release
			if (_abType == Item1)
			{
				if (!_delegate->ougisLayer && getTimeCount() == 0 && !_isLock && getGameLayer()->currentPlayer->getState() != State::DEAD)
				{
					if (_delegate->offCoin(_cost))
					{
						return true;
					}
				}
			}
			else if (_abType == GearBtn)
			{
				if (!_isLock)
				{
					getGameLayer()->onGear();
				}
				return false;
			}
			else if (_abType == GearItem)
			{
				if (!_delegate->ougisLayer && getTimeCount() == 0 && !_isLock)
				{
					if (_gearType == GearType::Gear06 && getGameLayer()->currentPlayer->getState() != State::DEAD)
					{
						return true;
					}
					else if (_gearType == GearType::Gear00 && _delegate->getSkillFinish())
					{
						return true;
					}
					else if (_gearType == GearType::Gear03)
					{
						return true;
					}
				}
			}
			// ougis click solution
			else if (_abType == OUGIS1)
			{
				if (_delegate->getSkillFinish() && _delegate->getOugisEnable(false) && !_isLock && !_delegate->ougisLayer)
				{
					_delegate->costCKR(15000, false);
					return true;
				}
			}
			else if (_abType == OUGIS2)
			{
				if (_delegate->getSkillFinish() && _delegate->getOugisEnable(true) && !_isLock && !_delegate->ougisLayer)
				{
					_delegate->costCKR(25000, true);
					return true;
				}
			}
			else
			{
				if (getTimeCount() == 0 && _delegate->getSkillFinish() && !_isLock && !_delegate->ougisLayer)
				{
					return true;
				}
			}
		}

		return false;
	}
	else
	{
		return true;
	}
}

void ActionButton::beganAnimation(bool isLock)
{
	// record the click time
	cc_timeval timeVal;
	CCTime::gettimeofdayCocos2d(&timeVal, 0);
	_clickTime = timeVal.tv_sec + timeVal.tv_usec / 1000;

	if (markSprite && _abType != OUGIS1 && _abType != OUGIS2)
	{
		if (!_freezeAction || _isColdChanged)
		{
			if (_isColdChanged)
			{
				_isColdChanged = false;
			}
			createFreezeAnimation();
		}

		setTimeCount(getCD());
		if (cdLabel)
		{
			cdLabel->removeFromParent();
			unschedule(schedule_selector(ActionButton::updateCDLabel));
		}
		cdLabel = CCLabelBMFont::create(to_cstr(getCD() / 1000), BattleUI::kFont);

#if !TOUCH_HUD
		cdLabel->setScale(15 / 36.0f);
		cdLabel->setPosition(Vec2(getPositionX() + getContentSize().width * getScale() / 2,
								  getPositionY() + getContentSize().height * getScale() / 2));
#else
		cdLabel->setScale(20 / 36.0f);
		cdLabel->setPosition(Vec2(getPositionX() + getContentSize().width / 2,
								  getPositionY() + getContentSize().height / 2));
#endif

		// On the pale ramen bowl the number is only readable above the shade
		_delegate->addChild(cdLabel, _abType == Item1 ? 600 : 200);
		schedule(schedule_selector(ActionButton::updateCDLabel), 1.0f);

		markSprite->stopAllActions();
		markSprite->runAction(_freezeAction);
	}
}

void ActionButton::watchPrice()
{
	costLabel = CCLabelBMFont::create(format("{} coins", _cost).c_str(), BattleUI::kFont);
	costLabel->setScale(11 / 36.0f);
	costLabel->setColor(ccc3(255, 206, 74));
	costLabel->setPosition(Vec2(getPositionX() + getContentSize().width * getScale() / 2, getPositionY() - 5));
	costLabel->setVisible(false);
	_delegate->addChild(costLabel, 200);
	schedule(schedule_selector(ActionButton::updatePrice), 0.1f);
}

void ActionButton::updatePrice(float dt)
{
	auto player = getGameLayer()->currentPlayer;
	bool isTooExpensive = to_int(_delegate->coinLabel->getString()) < to_int(_cost);
	bool isDead = player && player->getState() == State::DEAD;
	costLabel->setVisible(isVisible() && isTooExpensive);

	// The cooldown draws its own shade, and it goes first
	bool isBlocked = getTimeCount() == 0 && (isTooExpensive || isDead);
	if (isBlocked)
	{
		markSprite->stopAllActions();
		markSprite->setPercentage(100);
	}
	else if (_isBlocked && getTimeCount() == 0)
	{
		markSprite->setPercentage(0);
	}
	_isBlocked = isBlocked;
}

void ActionButton::setGearType(GearType type)
{
	auto gearIcon = Sprite::createWithSpriteFrameName(format("gear_{:02d}.png", (int)type).c_str());
	gearIcon->setScale(0.85f);
	gearIcon->setPosition(Vec2(18, 18));
	addChild(gearIcon);
	_gearType = type;

	if (gearSign)
	{
		gearSign->removeFromParent();
		gearSign = nullptr;
	}
}

void ActionButton::updateCDLabel(float dt)
{
	if (!_delegate->ougisLayer)
	{
		if (getTimeCount() > 1000)
		{
			int tempCount = getTimeCount() - 1000;
			setTimeCount(tempCount);
			if (cdLabel)
			{
				cdLabel->setString(to_cstr(tempCount / 1000));
			}
		}
		else
		{
			unschedule(schedule_selector(ActionButton::updateCDLabel));
			setTimeCount(0);
			if (cdLabel)
			{
				cdLabel->removeFromParent();
				cdLabel = nullptr;
			}
		}
	}
}

void ActionButton::setMarkSprite(const char *mark)
{
	auto tmpSprite = Sprite::createWithSpriteFrameName(mark);
	markSprite = ProgressTimer::create(tmpSprite);
	markSprite->setType(kCCProgressTimerTypeRadial);

	markSprite->setReverseDirection(true);
	markSprite->setPosition(getPosition());
	markSprite->setAnchorPoint(Vec2(0, 0));
#if TOUCH_HUD
#else
	markSprite->setScale(DESKTOP_UI_MASK_SCALE);
#endif
	_delegate->addChild(markSprite, 500);

	if (_abType == GearBtn)
	{
		if (getGameLayer()->_enableGear)
		{
			gearSign = BattleUI::sprite("battle_gear_add.png");
			gearSign->setPosition(Vec2(getPositionX() + 18, getPositionY() + 18));
			_delegate->addChild(gearSign, 500);
		}
	}
}

void ActionButton::setOugisMark()
{
	ougismarkSprite = Sprite::createWithSpriteFrameName("skill_freeze.png");
	ougismarkSprite->setPosition(getPosition());
	ougismarkSprite->setAnchorPoint(Vec2(0, 0));
	_delegate->addChild(ougismarkSprite, 500);
	if (_abType == OUGIS1)
	{
		lockLabel1 = CCLabelBMFont::create("LV2", BattleUI::kFont);
	}
	else
	{
		lockLabel1 = CCLabelBMFont::create("LV4", BattleUI::kFont);
	}

#if !TOUCH_HUD
	ougismarkSprite->setScale(DESKTOP_UI_SCALE);

	lockLabel1->setScale(12 / 36.0f);
	lockLabel1->setPosition(Vec2(getPositionX() + getContentSize().width * getScale() / 2,
								 getPositionY() + getContentSize().height * getScale() / 2));
#else
	lockLabel1->setScale(15 / 36.0f);
	lockLabel1->setPosition(Vec2(getPositionX() + getContentSize().width / 2,
								 getPositionY() + getContentSize().height / 2));
#endif
	_delegate->addChild(lockLabel1, 200);
}

// The curved bar on the right side of a special skill. Each full part pays for one use.
void ActionButton::setProgressMark()
{
	if (readyGlow)
		return;

	auto center = Vec2(getContentSize().width / 2, getContentSize().height / 2);
	auto addBar = [&](const char *name, int zOrder)
	{
		auto bar = ProgressTimer::create(Sprite::createWithSpriteFrameName(name));
		bar->setType(kCCProgressTimerTypeRadial);
		bar->setReverseDirection(true);
		bar->setScale(BattleUI::kScale);
		bar->setPosition(center);
		addChild(bar, zOrder);
		return bar;
	};
	chargeBar = addBar("battle_special_charge.png", 2);
	readyBar = addBar("battle_special_ready.png", 3);

	auto marks = BattleUI::sprite(_abType == OUGIS1 ? "battle_special_marks3.png" : "battle_special_marks2.png");
	marks->setPosition(center);
	addChild(marks, 4);

	readyGlow = BattleUI::sprite("battle_special_glow.png");
	readyGlow->setPosition(center);
	readyGlow->runAction(RepeatForever::create(newSequence(CCFadeTo::create(0.35f, 40), CCFadeTo::create(0.35f, 255))));
	addChild(readyGlow, 5);

	updateProgressMark();
}

void ActionButton::updateProgressMark()
{
	if (!readyGlow)
		return;

	auto player = getGameLayer()->currentPlayer;
	bool isFirst = _abType == OUGIS1;
	int uses = isFirst ? 3 : 2;
	float charge = isFirst ? player->getCKR() / 15000.0f : player->getCKR2() / 25000.0f;
	charge = MIN(charge, (float)uses);

	// A sliver of a new part would look like a stray pixel next to the line
	if (charge - floorf(charge) < 0.08f)
		charge = floorf(charge);

	// The bar covers the right half: 50 is the bottom, 100 the top
	chargeBar->setPercentage(50 + 50 * charge / uses);
	readyBar->setPercentage(50 + 50 * floorf(charge) / uses);
	readyGlow->setVisible(charge >= 1 && !_isLock);
}

void ActionButton::reset()
{
	clearClick();

	if (!_isLock && markSprite)
	{
		markSprite->stopAllActions();
		markSprite->setPercentage(0);
	}

	if (!_delegate->ougisLayer)
	{
		unschedule(schedule_selector(ActionButton::updateCDLabel));
		setTimeCount(0);
		if (cdLabel)
		{
			cdLabel->removeFromParent();
			cdLabel = nullptr;
		}
	}
}

void ActionButton::setLock()
{
	if (markSprite)
	{
		markSprite->stopAllActions();
		markSprite->setPercentage(100);
	}
	else
	{
		setMarkSprite("skill_freeze.png");
	}

	_isLock = true;
	updateProgressMark();
}

void ActionButton::unLock()
{
	if (markSprite)
	{
		markSprite->stopAllActions();
		markSprite->setPercentage(0);
	}

	_isLock = false;
	updateProgressMark();
}

void ActionButton::createFreezeAnimation()
{
	auto to = ProgressTo::create(0, 99.999f);

	int delay = getCD() / 1000;
	auto to1 = ProgressTo::create(delay, 0);

	Action *freezeAction;
	if (_isDoubleSkill)
	{
		auto callback = CallFunc::create(std::bind(&ActionButton::clearClick, this));
		freezeAction = newSequence(to, to1, callback);
	}
	else
	{
		freezeAction = newSequence(to, to1);
	}

	setFreezeAction(freezeAction);
}

void ActionButton::clearClick()
{
	_clickNum = 0;
}

void ActionButton::clearOugisMark()
{
	if (ougismarkSprite)
	{
		ougismarkSprite->removeAllChildrenWithCleanup(true);
	}

	for (Node *part : {(Node *)chargeBar, (Node *)readyBar, (Node *)readyGlow})
	{
		if (part)
			part->removeFromParent();
	}
	chargeBar = nullptr;
	readyBar = nullptr;
	readyGlow = nullptr;
}

ActionButton *ActionButton::create(const string &szImage)
{
	ActionButton *ab = new ActionButton();
	if (ab && ab->init(szImage))
	{
		ab->autorelease();
		return ab;
	}
	else
	{
		delete ab;
		return nullptr;
	}
}
