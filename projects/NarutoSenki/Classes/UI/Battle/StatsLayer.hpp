#pragma once
#include "BattleUI.hpp"
#include "Core/Hero.hpp"
#include "GameLayer.h"
#include "cocos-ext.h"
#include <map>

// Scoreboard with kills, deaths and assists. The match keeps running while it is open.
class StatsLayer : public Layer
{
public:
	CREATE_FUNC(StatsLayer);

	// Call once the fighters exist. Teams are remembered, because a mind-controlled fighter changes group for a while.
	void setup()
	{
		for (auto hero : getGameLayer()->_CharacterArray)
		{
			if (hero->isPlayerOrCom() && hero->isNotGuardian())
				_sides[hero->getCharId()] = hero->getGroup() == getGameLayer()->playerGroup ? 0 : 1;
		}
	}

	void toggle()
	{
		setVisible(!isVisible());
		if (isVisible())
			refresh(0);
	}

private:
	static constexpr float kColumnWidth = 178;
	static constexpr float kRowHeight = 27;
	static constexpr float kHeader = 40;
	static constexpr float kKills = 113, kDeaths = 138, kAssists = 163;

	Node *_content = nullptr;
	map<int, int> _sides; // by charId: 0 own team, 1 enemy team

	bool init()
	{
		RETURN_FALSE_IF(!Layer::init());

		addSprites("Result.plist"); // small portraits
		setVisible(false);
		schedule(schedule_selector(StatsLayer::refresh), 0.25f);
		return true;
	}

	// "SageNaruto" is shown as "Sage Naruto"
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

	void refresh(float dt)
	{
		if (!isVisible())
			return;

		auto player = getGameLayer()->currentPlayer;
		vector<Hero *> teams[2];
		for (auto hero : getGameLayer()->_CharacterArray)
		{
			auto side = _sides.find(hero->getCharId());
			if (side != _sides.end() && hero->isPlayerOrCom())
				teams[side->second].push_back(hero);
		}

		if (_content)
			_content->removeFromParent();
		_content = Node::create();
		addChild(_content);

		size_t rows = MAX(teams[0].size(), teams[1].size());
		float width = kColumnWidth * 2 + 12;
		float height = kHeader + rows * kRowHeight + 6;
		_content->setPosition(Vec2((winSize.width - width) / 2, (winSize.height - height) / 2));

		auto panel = extension::CCScale9Sprite::createWithSpriteFrameName("battle_panel.png");
		panel->setContentSize(CCSizeMake(width / BattleUI::kScale, height / BattleUI::kScale));
		panel->setScale(BattleUI::kScale);
		panel->setAnchorPoint(Vec2(0, 0));
		panel->setPosition(Vec2(0, 0));
		_content->addChild(panel);

		for (int side = 0; side < 2; side++)
		{
			float x = 6 + side * kColumnWidth;
			auto color = side == 0 ? BattleUI::kOwn : BattleUI::kEnemy;
			auto &team = teams[side];

			_content->addChild(BattleUI::label(side == 0 ? "Your team" : "Enemy team", x + 5, height - 14, 16, color, 0));
			const char *titles[] = {"K", "D", "A"};
			float columns[] = {kKills, kDeaths, kAssists};
			for (int i = 0; i < 3; i++)
				_content->addChild(BattleUI::label(titles[i], x + columns[i], height - 31, 12, BattleUI::kMuted));
			_content->addChild(BattleUI::rect(x + 4, height - kHeader + 1, kColumnWidth - 8, 1, color));

			for (size_t i = 0; i < team.size(); i++)
				addRow(team[i], x, height - kHeader - (i + 0.5f) * kRowHeight, team[i] == player);
		}
	}

	void addRow(Hero *hero, float x, float y, bool isPlayer)
	{
		if (isPlayer)
			_content->addChild(BattleUI::rect(x + 2, y, kColumnWidth - 4, kRowHeight - 2, BattleUI::kGold, 50));

		auto name = hero->getName();
		auto frame = SpriteFrameCache::sharedSpriteFrameCache()->spriteFrameByName((name + "_small.png").c_str());
		if (frame)
		{
			auto portrait = Sprite::createWithSpriteFrame(frame);
			portrait->setScale(0.85f);
			portrait->setPosition(Vec2(x + 19, y));
			if (hero->getState() == State::DEAD)
				portrait->setColor(ccc3(90, 90, 90));
			_content->addChild(portrait);
		}

		auto nameLabel = BattleUI::label(displayName(name), x + 37, y + 5, 13, isPlayer ? BattleUI::kGold : BattleUI::kText, 0);
		float maxWidth = kKills - 10 - 37;
		float nameWidth = nameLabel->getContentSize().width * nameLabel->getScale();
		if (nameWidth > maxWidth)
			nameLabel->setScale(nameLabel->getScale() * maxWidth / nameWidth);
		_content->addChild(nameLabel);
		_content->addChild(BattleUI::label(format("Level {}", hero->getLV()), x + 37, y - 6, 10, BattleUI::kMuted, 0));

		_content->addChild(BattleUI::label(to_cstr(hero->getKillNum()), x + kKills, y, 16, BattleUI::kText));
		_content->addChild(BattleUI::label(to_cstr(hero->_deadNum), x + kDeaths, y, 16, BattleUI::kText));
		_content->addChild(BattleUI::label(to_cstr(hero->_assistNum), x + kAssists, y, 16, BattleUI::kText));
	}
};
