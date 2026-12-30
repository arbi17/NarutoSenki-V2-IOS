#pragma once
#include "BattleUI.hpp"
#include "Core/Hero.hpp"
#include "GameLayer.h"

// The coin upgrade button with its price tag, and a paper note that says what a press did.
// Every press answers: bought, waiting for the current move to end, or what is still missing.
class UpgradeButton : public Layer
{
public:
	CREATE_FUNC(UpgradeButton);

	static constexpr float kWidth = 44, kHeight = 50; // touch area, tag and price together

	void setup()
	{
		setAnchorPoint(Vec2(0, 0));
		setContentSize(CCSize(kWidth, kHeight));

		_item = MenuItem::create(this, menu_selector(UpgradeButton::onPress));
		_item->setContentSize(CCSize(kWidth, kHeight));
		_item->setAnchorPoint(Vec2(0, 0));
		_menu = Menu::create(_item, nullptr);
		_menu->setPosition(Vec2(0, 0));
		addChild(_menu);

		_wait = addTag("battle_upgrade_wait.png");
		_ready = addTag("battle_upgrade_ready.png");
		_price = BattleUI::label("", kWidth / 2, 8, 13, BattleUI::kText);
		addChild(_price);

		refresh(0);
		schedule(schedule_selector(UpgradeButton::refresh), 0.1f);
	}

private:
	Menu *_menu = nullptr;
	MenuItem *_item = nullptr;
	Sprite *_wait = nullptr;
	Sprite *_ready = nullptr;
	CCLabelBMFont *_price = nullptr;
	Node *_note = nullptr;
	bool _isPending = false;	 // pressed, waiting for the current move to end
	int _announcedStep = -1; // the "ready" note shows once per step

	Sprite *addTag(const char *name)
	{
		auto tag = BattleUI::sprite(name);
		tag->setPosition(Vec2(kWidth / 2, kHeight - 17));
		addChild(tag);
		return tag;
	}

	static CharacterBase *getPlayer() { return getGameLayer()->currentPlayer; }

	// "RikudoNaruto" is shown as "Rikudo Naruto"
	static string displayName(const string &name)
	{
		string text;
		for (char c : name)
		{
			if (!text.empty() && isupper(c))
				text += ' ';
			text += c;
		}
		return text;
	}

	static string describe(const UpgradeStep &step)
	{
		return step.form.empty() ? format("+{}% health, +{}% skill damage", kMasteryHPPercent, kMasteryDamagePercent)
								 : format("New form: {}", displayName(step.form));
	}

	static string title(int step) { return format("Upgrade {} of {}", step + 1, kUpgradeSteps); }

	void refresh(float dt)
	{
		auto player = getPlayer();
		bool isShown = player && player->isUpgradeEnabled() && player->hasUpgradeLeft();
		_menu->setVisible(isShown);
		_price->setVisible(isShown);
		if (!isShown)
		{
			_wait->setVisible(false);
			_ready->setVisible(false);
			return;
		}

		if (_isPending)
			tryBuy();
		if (!player->hasUpgradeLeft())
			return;

		auto next = player->getNextUpgrade();
		bool isLevelReached = player->getLV() >= next.level;
		bool isReady = isLevelReached && player->getCoin() >= next.cost;
		_ready->setVisible(isReady);
		_wait->setVisible(!isReady);
		_price->setString(isLevelReached ? to_cstr(next.cost) : format("LV{}", next.level).c_str());
		_price->setColor(isReady ? BattleUI::kGold : BattleUI::kText);

		if (isReady && _announcedStep != player->_upgradeStep)
		{
			_announcedStep = player->_upgradeStep;
			if (!_isPending)
				showNote("Upgrade ready, tap to buy", describe(next));
		}
	}

	void onPress(Ref *sender)
	{
		auto player = getPlayer();
		if (!player || !player->hasUpgradeLeft())
			return;

		auto next = player->getNextUpgrade();
		if (player->getLV() < next.level)
			showNote(format("Unlocks at level {}", next.level), describe(next));
		else if (player->getCoin() < next.cost)
			showNote(format("Needs {} more coins", next.cost - player->getCoin()), describe(next));
		else if (!tryBuy())
		{
			_isPending = true;
			showNote("Coming after this move", describe(next));
		}
	}

	bool tryBuy()
	{
		auto player = getPlayer();
		int step = player->_upgradeStep;
		auto next = player->getNextUpgrade();
		if (!player->buyUpgrade())
		{
			// Keep waiting only while the upgrade can still be paid
			_isPending = _isPending && player->getLV() >= next.level && player->getCoin() >= next.cost;
			return false;
		}

		_isPending = false;
		SimpleAudioEngine::sharedEngine()->playEffect("Audio/Menu/confirm.ogg");
		showNote(title(step) + " bought", describe(next));
		_ready->stopAllActions();
		_wait->stopAllActions();
		for (auto tag : {_ready, _wait})
		{
			tag->setScale(BattleUI::kScale);
			tag->runAction(newSequence(ScaleTo::create(0.1f, BattleUI::kScale * 1.3f), ScaleTo::create(0.15f, BattleUI::kScale)));
		}
		return true;
	}

	// A strip of paper beside the button, gone after a few seconds
	void showNote(const string &head, const string &text)
	{
		constexpr float kLeft = kWidth + 2, kNoteHeight = 30, kPadding = 7;
		constexpr float kMiddle = kHeight - 17;
		const ccColor3B kWood = {92, 28, 26}, kPaper = {226, 207, 164};

		if (_note)
			_note->removeFromParent();
		_note = Node::create();
		addChild(_note);

		auto headLabel = BattleUI::ink(head, kLeft + kPadding, kMiddle + 6, 12, BattleUI::kEnemy, 0);
		auto textLabel = BattleUI::ink(text, kLeft + kPadding, kMiddle - 7, 12, BattleUI::kInk, 0);
		float width = kPadding * 2 + max(headLabel->getContentSize().width * headLabel->getScale(),
										 textLabel->getContentSize().width * textLabel->getScale());
		_note->addChild(BattleUI::rect(kLeft - 2, kMiddle, width + 4, kNoteHeight + 2, kWood));
		_note->addChild(BattleUI::rect(kLeft, kMiddle, width, kNoteHeight - 2, kPaper));
		_note->addChild(headLabel);
		_note->addChild(textLabel);
		_note->runAction(newSequence(DelayTime::create(3), CallFunc::create([this] { _note->removeFromParent(); _note = nullptr; })));
	}
};
