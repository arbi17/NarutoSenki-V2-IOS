#pragma once
#include "BattleUI.hpp"
#include "Core/Hero.hpp"
#include "GameLayer.h"

// Icons with the seconds left for every effect on the player's fighter.
// It reads the fighter's state each time instead of being told about changes,
// so death, a transformation or an effect that is cut short always clears its icon.
class BuffBar : public Layer
{
public:
	CREATE_FUNC(BuffBar);

	void setup()
	{
		setAnchorPoint(Vec2(0, 0));
		refresh(0);
		schedule(schedule_selector(BuffBar::refresh), kRefresh);
	}

private:
	static constexpr float kRefresh = 0.1f;
	static constexpr float kSlotWidth = 34;
	static constexpr float kEnding = 3; // blinks for the last seconds

	struct Slot
	{
		CharacterBase::BuffType type;
		Sprite *icon = nullptr;
		CCLabelBMFont *seconds = nullptr;
	};
	vector<Slot> _slots;

	static const char *getIcon(CharacterBase::BuffType type)
	{
		using Type = CharacterBase::BuffType;
		switch (type)
		{
		case Type::Heal:
			return "battle_buff_heal.png";
		case Type::Chakra:
			return "battle_buff_chakra.png";
		case Type::Power:
			return "battle_buff_power.png";
		case Type::Form:
			return "battle_buff_form.png";
		case Type::Armor:
			return "battle_buff_armor.png";
		case Type::Hidden:
			return "battle_buff_hidden.png";
		case Type::Speed:
			return "battle_buff_speed.png";
		case Type::Bleed:
			return "battle_buff_bleed.png";
		case Type::Slow:
			return "battle_buff_slow.png";
		}
		return "battle_buff_form.png";
	}

	void refresh(float dt)
	{
		auto player = getGameLayer()->currentPlayer;
		vector<CharacterBase::ActiveBuff> buffs;
		if (player)
			buffs = player->getActiveBuffs();

		bool isSame = buffs.size() == _slots.size();
		for (size_t i = 0; isSame && i < buffs.size(); i++)
			isSame = buffs[i].type == _slots[i].type;
		if (!isSame)
			rebuild(buffs);

		for (size_t i = 0; i < buffs.size(); i++)
		{
			float timeLeft = buffs[i].timeLeft;
			auto &slot = _slots[i];
			slot.seconds->setString(timeLeft < 0 ? "" : to_cstr((int)ceilf(timeLeft)));
			bool isEnding = timeLeft >= 0 && timeLeft <= kEnding;
			slot.seconds->setColor(isEnding ? BattleUI::kGold : BattleUI::kText);
			slot.icon->setOpacity(isEnding && fmodf(timeLeft, 0.5f) < 0.25f ? 110 : 255);
		}
	}

	void rebuild(const vector<CharacterBase::ActiveBuff> &buffs)
	{
		removeAllChildren();
		_slots.clear();
		for (auto &buff : buffs)
		{
			float x = _slots.size() * kSlotWidth;
			Slot slot;
			slot.type = buff.type;
			slot.icon = BattleUI::sprite(getIcon(buff.type));
			slot.icon->setAnchorPoint(Vec2(0, 0.5f));
			slot.icon->setPosition(Vec2(x, 0));
			addChild(slot.icon);
			slot.seconds = BattleUI::label("", x + 19, 0, 12, BattleUI::kText, 0);
			addChild(slot.seconds);
			_slots.push_back(slot);
		}
	}
};
