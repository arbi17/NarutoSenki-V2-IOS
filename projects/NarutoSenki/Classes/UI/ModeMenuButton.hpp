#pragma once
#include "UI/GameModeLayer.h"
#include "UI/MenuUI.hpp"

// One mode as a small hanging scroll: symbol, name and a few words
class ModeMenuButton : public Sprite, public CCTouchDelegate
{
private:
	Sprite *lockMask = nullptr;
	CCLabelBMFont *noteLabel = nullptr;

public:
	PROP(GameModeLayer *, _gameModeLayer, Delegate);

	GameMode mode;

	bool init(const char *icon, const string &name, const string &note)
	{
		RETURN_FALSE_IF(!Sprite::initWithSpriteFrameName("menu_card.png"));
		setAnchorPoint(Vec2(0.5, 0.5));
		setScale(BattleUI::kScale);

		const float middle = getContentSize().width / 2;
		auto symbol = Sprite::createWithSpriteFrameName(icon);
		symbol->setPosition(Vec2(middle, 61 * MenuUI::kPixels));
		symbol->setScale(symbol->getContentSize().width > 200 ? 1.0f : 1.4f);
		addChild(symbol);
		addChild(BattleUI::ink(name, middle, 35 * MenuUI::kPixels, 20 * MenuUI::kPixels), 2);
		noteLabel = BattleUI::ink(note, middle, 18 * MenuUI::kPixels, 12 * MenuUI::kPixels, BattleUI::kFadedInk);
		addChild(noteLabel, 2);
		return true;
	}

	void onEnter()
	{
		Sprite::onEnter();
		Director::sharedDirector()->getTouchDispatcher()->addTargetedDelegate(this, 10, true);
	}

	void onExit()
	{
		Sprite::onExit();
		Director::sharedDirector()->getTouchDispatcher()->removeDelegate(this);
	}

	CCRect getRect()
	{
		CCSize size = getContentSize();
		return CCRect(0, 0, size.width, size.height);
	}

	bool ccTouchBegan(Touch *touch, Event *event)
	{
		return getRect().containsPoint(convertTouchToNodeSpace(touch));
	}

	void ccTouchEnded(Touch *touch, Event *event)
	{
		// Sliding off the card cancels the tap
		if (!getRect().containsPoint(convertTouchToNodeSpace(touch)))
			return;
		SimpleAudioEngine::sharedEngine()->playEffect("Audio/Menu/confirm.ogg");
		_gameModeLayer->selectMode(mode);
	}

	void setChosen(bool chosen)
	{
		setDisplayFrame(getSpriteFrame(chosen ? "menu_card_on.png" : "menu_card.png"));
		setScale(BattleUI::kScale * (chosen ? 1.06f : 1));
		setZOrder(chosen ? 1 : 0);
	}

	bool isLocked()
	{
		return lockMask != nullptr;
	}

	void lock()
	{
		if (lockMask == nullptr)
		{
			setColor(ccc3(176, 164, 156));
			lockMask = Sprite::createWithSpriteFrameName("menu_chain.png");
			lockMask->setPosition(Vec2(getContentSize().width / 2, getContentSize().height / 2));
			lockMask->setOpacity(150);
			addChild(lockMask, 1); // behind the words, so they stay readable
			noteLabel->setColor(BattleUI::kInk);
		}
	}

	void unlock()
	{
		if (lockMask)
		{
			setColor(ccc3(255, 255, 255));
			lockMask->removeFromParent();
			lockMask = nullptr;
			noteLabel->setColor(BattleUI::kFadedInk);
		}
	}

	static ModeMenuButton *create(const char *icon, const string &name, const string &note)
	{
		ModeMenuButton *mb = new ModeMenuButton();
		if (mb && mb->init(icon, name, note))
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
};
