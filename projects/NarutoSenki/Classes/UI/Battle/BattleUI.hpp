#pragma once
#include "Defines.h"

// Shared pieces of the battle panels. The sheet is built by tools/select_ui/build_battle_ui.py
namespace BattleUI
{
	constexpr float kScale = 1 / 3.0f; // the sheet has 3 pixels per game unit
	constexpr const char *kFont = "Fonts/pixel.fnt";

	const ccColor3B kOwn = {74, 158, 255};
	const ccColor3B kEnemy = {255, 78, 70};
	const ccColor3B kText = {244, 234, 212};
	const ccColor3B kMuted = {150, 142, 134};
	const ccColor3B kGold = {255, 206, 74};

	inline Sprite *sprite(const char *name)
	{
		auto sp = Sprite::createWithSpriteFrameName(name);
		sp->setScale(kScale);
		return sp;
	}

	// A filled rectangle, anchored at its left edge
	inline Sprite *rect(float x, float y, float width, float height, ccColor3B color, GLubyte opacity = 255)
	{
		auto sp = Sprite::createWithSpriteFrameName("battle_dot.png");
		sp->setAnchorPoint(Vec2(0, 0.5f));
		sp->setPosition(Vec2(x, y));
		sp->setScaleX(width / sp->getContentSize().width);
		sp->setScaleY(height / sp->getContentSize().height);
		sp->setColor(color);
		sp->setOpacity(opacity);
		return sp;
	}

	inline CCLabelBMFont *label(const string &text, float x, float y, float size, ccColor3B color, float anchorX = 0.5f)
	{
		auto lb = CCLabelBMFont::create(text.c_str(), kFont);
		lb->setScale(size / 36.0f); // the font is 36 pixels tall
		lb->setAnchorPoint(Vec2(anchorX, 0.5f));
		lb->setPosition(Vec2(x, y));
		lb->setColor(color);
		return lb;
	}
} // namespace BattleUI
