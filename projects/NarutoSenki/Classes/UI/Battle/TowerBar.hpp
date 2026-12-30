#pragma once
#include "BattleUI.hpp"
#include "Core/Tower/Tower.hpp"
#include "GameLayer.h"

// Every tower's health at the top of the screen, in the same order as on the minimap
class TowerBar : public Layer
{
public:
	static constexpr float kSlotWidth = 39;
	static constexpr float kHeight = 32;

	CREATE_FUNC(TowerBar);

	// Call once the towers exist. The bar hangs from y, centered between minX and maxX, and shrinks on narrow screens.
	void setup(float minX, float maxX, float y)
	{
		vector<Tower *> towers = getGameLayer()->_TowerArray;
		std::sort(towers.begin(), towers.end(), [](Tower *a, Tower *b)
				  { return a->getSpawnPoint().x < b->getSpawnPoint().x; });

		float width = towers.size() * kSlotWidth + kGap + kRod * 2;
		float scale = MIN(1.0f, (maxX - minX - 8) / width);
		setAnchorPoint(Vec2(0, 0));
		setScale(scale);
		setPosition(Vec2((minX + maxX - width * scale) / 2, y - kHeight * scale));
		auto scroll = BattleUI::sprite("battle_tower_scroll.png");
		scroll->setPosition(Vec2(width / 2, kHeight / 2));
		scroll->setScaleX(width / scroll->getContentSize().width);
		addChild(scroll);

		auto ownGroup = getGameLayer()->playerGroup;
		float slotX = kRod;
		for (size_t i = 0; i < towers.size(); i++)
		{
			auto tower = towers[i];
			// The seal stamp on the scroll separates the teams
			if (i > 0 && towers[i - 1]->getGroup() != tower->getGroup())
				slotX += kGap;

			bool isBase = tower->getName() == TowerEnum::KonohaCenter || tower->getName() == TowerEnum::AkatsukiCenter;
			auto color = tower->getGroup() == ownGroup ? BattleUI::kOwn : BattleUI::kEnemy;
			float middle = slotX + kSlotWidth / 2;

			Slot slot;
			slot.charId = tower->getCharId();
			slot.color = color;
			slot.icon = BattleUI::sprite(isBase ? "battle_base.png" : "battle_tower.png");
			slot.icon->setPosition(Vec2(middle - 11, 20));
			slot.icon->setColor(color);
			addChild(slot.icon);

			slot.percent = BattleUI::ink("100", middle + 8, 20, 13);
			addChild(slot.percent);

			auto track = createStroke(middle);
			track->setColor(BattleUI::kFadedInk);
			track->setOpacity(90);
			addChild(track);
			slot.fill = createStroke(middle);
			slot.fill->setColor(color);
			slot.fullRect = slot.fill->getTextureRect();
			addChild(slot.fill);

			_slots.push_back(slot);
			slotX += kSlotWidth;
		}

		refresh(0);
		schedule(schedule_selector(TowerBar::refresh), kRefresh);
	}

private:
	static constexpr float kGap = 17; // for the seal stamp
	static constexpr float kRod = 8;
	static constexpr float kBarWidth = 34;
	static constexpr float kRefresh = 0.2f;
	static constexpr float kAlert = 1.5f; // keeps blinking this long after a hit

	struct Slot
	{
		int charId = 0;
		ccColor3B color;
		Sprite *icon = nullptr;
		Sprite *fill = nullptr;
		CCLabelBMFont *percent = nullptr;
		CCRect fullRect;
		float health = 1;
		float alert = 0;
		bool isLit = false;
		bool isDestroyed = false;
	};
	vector<Slot> _slots;

	static Sprite *createStroke(float middle)
	{
		auto sp = BattleUI::sprite("battle_health.png");
		sp->setAnchorPoint(Vec2(0, 0.5f));
		sp->setPosition(Vec2(middle - kBarWidth / 2, 8));
		sp->setScaleX(kBarWidth / sp->getContentSize().width);
		return sp;
	}

	void refresh(float dt)
	{
		for (auto &slot : _slots)
		{
			if (slot.isDestroyed)
				continue;

			// Destroyed towers leave the array, so look the tower up every time instead of keeping a pointer
			Tower *tower = nullptr;
			for (auto it : getGameLayer()->_TowerArray)
			{
				if (it->getCharId() == slot.charId)
					tower = it;
			}
			float health = tower ? tower->getHpPercent() : 0;

			if (health <= 0)
			{
				setDestroyed(slot);
				continue;
			}

			slot.alert = health < slot.health ? kAlert : slot.alert - dt;
			slot.health = health;
			// Show less of the brush stroke instead of squeezing it
			auto rect = slot.fullRect;
			rect.size.width *= MIN(health, 1.0f);
			slot.fill->setTextureRect(rect);
			// Never show 0 for a tower that still stands
			slot.percent->setString(to_cstr(MIN((int)ceilf(health * 100), 100)));

			slot.isLit = slot.alert > 0 && !slot.isLit;
			slot.icon->setColor(slot.isLit ? ccWHITE : slot.color);
			slot.percent->setColor(health <= 0.3f ? BattleUI::kEnemy : BattleUI::kInk);
		}
	}

	void setDestroyed(Slot &slot)
	{
		slot.isDestroyed = true;
		slot.icon->setDisplayFrame(getSpriteFrame("battle_ruin.png"));
		slot.icon->setColor(BattleUI::kFadedInk);
		slot.fill->setVisible(false);
		slot.percent->setString("0");
		slot.percent->setColor(BattleUI::kFadedInk);
	}
};
