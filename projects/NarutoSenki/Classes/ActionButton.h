#pragma once
#include "Defines.h"

class HudLayer;

class ActionButton : public Sprite, public CCTouchDelegate
{
public:
	ActionButton();

	int _clickNum;
	float _clickTime;
	ProgressTimer *markSprite;
	Sprite *ougismarkSprite;
	Sprite *proressmarkSprite;
	Sprite *proressblinkSprite;
	Sprite *progressPointSprite;
	Sprite *proressblinkMask;
	const char *_cost;
	ClippingNode *clipper;
	bool _isLock;

	bool _isColdChanged;

	bool init(const string &szImage);
	// Shows a UI.png picture and keeps the size and touch area of the button
	void setIcon(const string &szImage);
	// Adds the lacquered frame. Needs the button type.
	void addFrame();
	void draw();
	bool isCanClick();
	CCRect getRect();

	void click();
	void retryClick(float dt);
	void setMarkSprite(const char *mark);
	void setOugisMark();
	void setProgressMark();
	void updateProgressMark();
	void reset();

	Sprite *gearSign;
	CCLabelBMFont *cdLabel;

	CCLabelBMFont *lockLabel1;
	CCLabelBMFont *lockLabel2;

	bool _isMarkVisable;

	PROP(ABType, _abType, ABType);
	GearType _gearType;

	PROP_UInt(_cooldown, CD);
	PROP(bool, _isDoubleSkill, DoubleSkill);
	PROP_UInt(_timeCount, TimeCount);

	void setLock();
	void unLock();
	void clearOugisMark();
	void setGearType(GearType type);

	PROP_PTR(Action, _freezeAction, FreezeAction);
	PROP(HudLayer *, _delegate, Delegate);
	// Shades the button and shows its price while it can't be paid, or while the fighter is down.
	// Needs the final position, the delegate and the mark sprite.
	void watchPrice();
	void updatePrice(float dt);
	void beganAnimation(bool isLock = false);
	void updateCDLabel(float dt);

	static ActionButton *create(const string &szImage);

protected:
	// An early tap on a skill is kept for this long
	static constexpr float kInputBuffer = 0.2f;
	float _bufferTime = 0;

	CCLabelBMFont *costLabel = nullptr;
	bool _isBlocked = false;
	bool _isReplaced = false; // the frame is drawn instead of the UI.png picture

	void onEnter();
	void onExit();
	bool ccTouchBegan(Touch *touch, Event *event);
	void ccTouchEnded(Touch *touch, Event *event);

	void createFreezeAnimation();
	void clearClick();

	bool containsTouchLocation(Touch *touch);
};
