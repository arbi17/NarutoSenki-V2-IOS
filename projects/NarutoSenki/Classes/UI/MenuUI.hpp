#pragma once
#include "UI/Battle/BattleUI.hpp"
#include "Utils/SafeArea.hpp"
#include "cocos-ext.h"
#include <algorithm>
#include <functional>

// Shared pieces of the main menu and the mode screen. The art is built by tools/select_ui/build_menu_ui.py
namespace MenuUI
{
	constexpr float kPixels = 3; // sheet pixels per game unit
	const ccColor3B kCream = BattleUI::kText;

	// Space at the left and right edges, clear of the camera
	inline float side()
	{
		return std::max(SafeArea::get().side, 12.0f);
	}

	// The village at dusk. It is wider than any phone, so only its sides are cut off.
	inline void addBackground(Layer *layer, GLubyte shade)
	{
		auto bg = Sprite::create("MenuBG.png");
		bg->getTexture()->setAliasTexParameters();
		bg->setPosition(Vec2(winSize.width / 2, winSize.height / 2));
		bg->setScale(std::max(1.0f, std::max(winSize.width / bg->getContentSize().width, winSize.height / bg->getContentSize().height)));
		layer->addChild(bg, -100);
		if (shade > 0)
			layer->addChild(LayerColor::create(ccc4(20, 8, 16, shade)), -99);
	}

	// Pieces on a button use the button's own size, in sheet pixels, with the origin at its lower left
	struct Button
	{
		const char *frame;
		const char *icon;
		string text;
		float fontSize;
		bool onPaper;
		float iconX; // game units from the left edge; the text is centered in the rest
		float textX;
		float textY = 0; // game units above the middle
	};

	inline Sprite *face(const Button &button, bool pressed)
	{
		auto bg = Sprite::createWithSpriteFrameName(button.frame);
		const auto size = bg->getContentSize();
		if (button.icon)
		{
			auto icon = Sprite::createWithSpriteFrameName(button.icon);
			icon->setPosition(Vec2(button.iconX * kPixels, size.height / 2));
			icon->setScale(button.onPaper ? size.height / 72 : 1);
			bg->addChild(icon);
		}
		const auto create = button.onPaper ? BattleUI::ink : BattleUI::label;
		auto text = create(button.text, button.textX * kPixels, size.height / 2 + button.textY * kPixels,
						   button.fontSize * kPixels, button.onPaper ? BattleUI::kInk : kCream, 0.5f);
		bg->addChild(text);
		if (pressed)
			bg->setColor(ccc3(190, 176, 160));
		return bg;
	}

	inline MenuItemSprite *button(const Button &data, float x, float y, Ref *target, SEL_MenuHandler handler)
	{
		auto item = MenuItemSprite::create(face(data, false), face(data, true), target, handler);
		item->setScale(BattleUI::kScale);
		item->setPosition(Vec2(x, y));
		return item;
	}

	inline void addTitle(Layer *layer, const string &text)
	{
		auto board = BattleUI::sprite("menu_title.png");
		const float x = side() + 68, y = winSize.height - 20;
		board->setPosition(Vec2(x, y));
		layer->addChild(board, 3);
		layer->addChild(BattleUI::label(text, x, y, 17, BattleUI::kGold), 4);
	}

	// A frame whose corners keep their size
	inline CCNode *stretched(const char *name, float corner, float x, float y, float width, float height)
	{
		auto frame = CCSpriteFrameCache::sharedSpriteFrameCache()->spriteFrameByName(name);
		const float edge = corner * kPixels, middle = frame->getRect().size.width - 2 * edge;
		auto box = cocos2d::extension::CCScale9Sprite::createWithSpriteFrame(frame, CCRect(edge, edge, middle, middle));
		box->setPreferredSize(CCSize(width * kPixels, height * kPixels));
		box->setScale(BattleUI::kScale);
		box->setAnchorPoint(Vec2(0, 0));
		box->setPosition(Vec2(x, y));
		return box;
	}

	inline CCNode *panel(float x, float y, float width, float height)
	{
		return stretched("menu_panel.png", 8, x, y, width, height);
	}

	// The button in the top right corner that leaves a screen
	inline Menu *backButton(Ref *target, SEL_MenuHandler handler)
	{
		auto menu = Menu::create(button({"menu_button.png", "menu_icon_back.png", "Back", 15, false, 15, 42},
										winSize.width - side() - 35, winSize.height - 20, target, handler), nullptr);
		menu->setPosition(Vec2(0, 0));
		return menu;
	}

	inline Sprite *rect(float width, float height, ccColor3B color, GLubyte opacity)
	{
		auto dot = Sprite::createWithSpriteFrameName("menu_dot.png");
		dot->setAnchorPoint(Vec2(0, 0));
		dot->setScaleX(width / dot->getContentSize().width);
		dot->setScaleY(height / dot->getContentSize().height);
		dot->setColor(color);
		dot->setOpacity(opacity);
		return dot;
	}
} // namespace MenuUI
