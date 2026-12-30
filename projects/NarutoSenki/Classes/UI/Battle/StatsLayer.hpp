#pragma once
#include "BattleUI.hpp"
#include "Core/Hero.hpp"
#include "GameLayer.h"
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

		addScroll(width, height);

		for (int side = 0; side < 2; side++)
		{
			float x = 6 + side * kColumnWidth;
			auto color = side == 0 ? BattleUI::kOwn : BattleUI::kEnemy;
			auto &team = teams[side];

			auto banner = BattleUI::sprite("battle_banner.png");
			banner->setAnchorPoint(Vec2(0, 0.5f));
			banner->setPosition(Vec2(x + 5, height - 15));
			banner->setColor(color);
			_content->addChild(banner);
			_content->addChild(BattleUI::label(side == 0 ? "Your team" : "Enemy team", x + 11, height - 14, 16, BattleUI::kText, 0));
			const char *titles[] = {"K", "D", "A"};
			float columns[] = {kKills, kDeaths, kAssists};
			for (int i = 0; i < 3; i++)
				_content->addChild(BattleUI::ink(titles[i], x + columns[i], height - 31, 13, BattleUI::kFadedInk));
			_content->addChild(BattleUI::rect(x + 4, height - kHeader + 1, kColumnWidth - 8, 1, color));

			for (size_t i = 0; i < team.size(); i++)
				addRow(team[i], x, height - kHeader - (i + 0.5f) * kRowHeight, team[i] == player);
		}
	}

	// A hanging scroll. Its rods and border go around the given area.
	void addScroll(float width, float height)
	{
		for (int half = 0; half < 2; half++)
		{
			auto add = [&](const char *name, float y, float stretchTo)
			{
				auto sp = BattleUI::sprite(name);
				sp->setFlipX(half == 1);
				sp->setAnchorPoint(Vec2(half == 0 ? 1 : 0, 0));
				sp->setPosition(Vec2(width / 2, y));
				if (stretchTo > 0)
					sp->setScaleY(stretchTo / sp->getContentSize().height);
				_content->addChild(sp);
			};
			add("battle_board_body.png", 0, height);
			add("battle_board_top.png", height - 2, 0);
			add("battle_board_bottom.png", -10, 0);
		}
	}

	void addRow(Hero *hero, float x, float y, bool isPlayer)
	{
		if (isPlayer)
			_content->addChild(BattleUI::rect(x + 2, y, kColumnWidth - 4, kRowHeight - 2, ccc3(214, 150, 40), 90));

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

		auto nameLabel = BattleUI::ink(displayName(name), x + 37, y + 5, 13, BattleUI::kInk, 0);
		float maxWidth = kKills - 10 - 37;
		float nameWidth = nameLabel->getContentSize().width * nameLabel->getScale();
		if (nameWidth > maxWidth)
			nameLabel->setScale(nameLabel->getScale() * maxWidth / nameWidth);
		_content->addChild(nameLabel);
		_content->addChild(BattleUI::ink(format("Level {}", hero->getLV()), x + 37, y - 6, 10, BattleUI::kFadedInk, 0));

		_content->addChild(BattleUI::ink(to_cstr(hero->getKillNum()), x + kKills, y, 16, BattleUI::kInk));
		_content->addChild(BattleUI::ink(to_cstr(hero->_deadNum), x + kDeaths, y, 16, BattleUI::kInk));
		_content->addChild(BattleUI::ink(to_cstr(hero->_assistNum), x + kAssists, y, 16, BattleUI::kInk));
	}
};
