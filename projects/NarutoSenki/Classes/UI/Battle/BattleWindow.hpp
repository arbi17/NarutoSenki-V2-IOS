#pragma once
#include "UI/Battle/BattleUI.hpp"

// Pieces of the pause screen, the equipment shop and the kill streaks.
// The sheet has one pixel per game unit and is built by tools/select_ui/build_battle_ui.py
namespace BattleWindow
{
	const ccColor3B kPressed = {190, 176, 160};

	inline void load()
	{
		addSprites("BattleWindow.plist");
		auto texture = TextureCache::sharedTextureCache()->textureForKey("BattleWindow.png");
		if (texture)
			texture->setAliasTexParameters();
	}

	// A board with its text in the middle. Its content size is the touch area.
	inline Sprite *board(const char *frame, const char *text, float fontSize, ccColor3B color)
	{
		auto bg = Sprite::createWithSpriteFrameName(frame);
		const auto size = bg->getContentSize();
		bg->addChild(BattleUI::label(text, size.width / 2, size.height / 2, fontSize, color));
		return bg;
	}

	inline MenuItemSprite *button(const char *frame, const char *text, float fontSize, Ref *target, SEL_MenuHandler handler)
	{
		auto pressed = board(frame, text, fontSize, BattleUI::kText);
		pressed->setColor(kPressed);
		return MenuItemSprite::create(board(frame, text, fontSize, BattleUI::kText), pressed, target, handler);
	}

	// Lit while on, gray while off
	inline MenuItemSprite *toggle(const string &name, const char *text, Ref *target, SEL_MenuHandler handler)
	{
		return MenuItemSprite::create(board(("window_" + name + "_on.png").c_str(), text, 13, BattleUI::kText),
									  board(("window_" + name + "_off.png").c_str(), text, 13, ccc3(158, 146, 136)),
									  target, handler);
	}
} // namespace BattleWindow
