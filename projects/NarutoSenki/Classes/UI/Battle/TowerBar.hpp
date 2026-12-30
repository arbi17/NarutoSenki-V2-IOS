#pragma once
#include "BattleUI.hpp"
#include "Core/Tower/Tower.hpp"
#include "GameLayer.h"

// Every tower's health at the top of the screen, in the same order as on the minimap
class TowerBar : public Layer
{
public:
	static constexpr float kSlotWidth = 43;
	static constexpr float kHeight = 32;

	CREATE_FUNC(TowerBar);

	// Call once the towers exist. The bar hangs from y, centered between minX and maxX, and shrinks on narrow screens.
	void setup(float minX, float maxX, float y)
	{
		vector<Tower *> towers = getGameLayer()->_TowerArray;
		std::sort(towers.begin(), towers.end(), [](Tower *a, Tower *b)
				  { return a->getSpawnPoint().x < b->getSpawnPoint().x; });

		float width = towers.size() * kSlotWidth + kGap;
		float scale = MIN(1.0f, (maxX - minX - 8) / width);
		setAnchorPoint(Vec2(0, 0));
		setScale(scale);
		setPosition(Vec2((minX + maxX - width * scale) / 2, y - kHeight * scale));
		addChild(BattleUI::rect(0, kHeight / 2, width, kHeight, ccBLACK, 110));

		auto ownGroup = getGameLayer()->playerGroup;
		float slotX = 0;
		for (size_t i = 0; i < towers.size(); i++)
		{
			auto tower = towers[i];
			if (i > 0 && towers[i - 1]->getGroup() != tower->getGroup())
			{
				addChild(BattleUI::rect(slotX + kGap / 2 - 0.5f, kHeight / 2, 1, kHeight - 10, BattleUI::kMuted));
				slotX += kGap;
			}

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

			slot.percent = BattleUI::label("100", middle + 8, 20, 12, BattleUI::kText);
			addChild(slot.percent);

			addChild(BattleUI::rect(middle - kBarWidth / 2 - 1, 7, kBarWidth + 2, 6, ccBLACK));
			slot.fill = BattleUI::rect(middle - kBarWidth / 2, 7, kBarWidth, 4, color);
			slot.fullScale = slot.fill->getScaleX();
			addChild(slot.fill);

			_slots.push_back(slot);
			slotX += kSlotWidth;
		}

		refresh(0);
		schedule(schedule_selector(TowerBar::refresh), kRefresh);
	}

private:
	static constexpr float kGap = 9;
	static constexpr float kBarWidth = 36;
	static constexpr float kRefresh = 0.2f;
	static constexpr float kAlert = 1.5f; // keeps blinking this long after a hit

	struct Slot
	{
		int charId = 0;
		ccColor3B color;
		Sprite *icon = nullptr;
		Sprite *fill = nullptr;
		CCLabelBMFont *percent = nullptr;
		float fullScale = 1;
		float health = 1;
		float alert = 0;
		bool isLit = false;
		bool isDestroyed = false;
	};
	vector<Slot> _slots;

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
			slot.fill->setScaleX(slot.fullScale * MIN(health, 1.0f));
			// Never show 0 for a tower that still stands
			slot.percent->setString(to_cstr(MIN((int)ceilf(health * 100), 100)));

			slot.isLit = slot.alert > 0 && !slot.isLit;
			slot.icon->setColor(slot.isLit ? ccWHITE : slot.color);
			slot.percent->setColor(health <= 0.3f ? BattleUI::kGold : BattleUI::kText);
		}
	}

	void setDestroyed(Slot &slot)
	{
		slot.isDestroyed = true;
		slot.icon->setDisplayFrame(getSpriteFrame("battle_ruin.png"));
		slot.icon->setColor(ccc3(205, 198, 188));
		slot.fill->setVisible(false);
		slot.percent->setString("0");
		slot.percent->setColor(BattleUI::kMuted);
	}
};
