#pragma once
#include "CharacterBase.h"

class HPBar : public Sprite
{
public:
	bool init(const char *szImage);

	void changeBar(const char *szImage);
	void loseHP(float percent);
	// Our character can remove us while loseHP() runs, so stay alive until the end of the frame
	void cleanup() override { Sprite::cleanup(); retain(); autorelease(); }

	PROP(CharacterBase *, _delegate, Delegate);
	PROP_PTR(Sprite, hpBottom, HPBottom);
	PROP_PTR(Sprite, hpBar, HPBAR);

	static HPBar *create(const char *szImage);
};
