#include "CreditsLayer.h"
#include "StartMenu.h"
#include "UI/MenuUI.hpp"
#include "Constants/UiFlowKeys.hpp"
#include "Data/Config.h"
#include <sstream>

USING_NS_CC_EXT;

static constexpr const char *kCreditsFile = "Config/credits.txt";
static constexpr float kListWidth = 410;
static constexpr float kListBottom = 28; // the paper between the rods
static constexpr float kListTopMargin = 48;

static string trim(const string &text)
{
	auto begin = text.find_first_not_of(" \t\r");
	if (begin == string::npos)
		return "";
	return text.substr(begin, text.find_last_not_of(" \t\r") - begin + 1);
}

// Text is drawn at three times its size and scaled down, so it stays sharp on a phone.
static CCLabelTTF *createText(const string &text, float size, const ccColor3B &color)
{
	auto label = CCLabelTTF::create(text.c_str(), FONT_NAME, size * 3, CCSize((kListWidth - 30) * 3, 0), kCCTextAlignmentCenter);
	label->setScale(1 / 3.0f);
	label->setColor(color);
	return label;
}

// The list lives in Resources/Config/credits.txt, which explains its own format.
vector<CreditsLayer::Section> CreditsLayer::loadSections()
{
	vector<Section> sections;
	unsigned long size = 0;
	auto data = FileUtils::sharedFileUtils()->getFileData(kCreditsFile, "rb", &size);
	if (data == nullptr)
		return sections;
	string text((const char *)data, size);
	delete[] data;
	if (text.compare(0, 3, "\xEF\xBB\xBF") == 0) // added by some Windows editors
		text.erase(0, 3);

	stringstream lines(text);
	string line;
	while (getline(lines, line))
	{
		line = trim(line);
		if (line.empty() || line[0] == '#')
			continue;
		if (line[0] == '[' && line.back() == ']')
		{
			sections.push_back({trim(line.substr(1, line.size() - 2)), {}});
			continue;
		}
		if (sections.empty())
			continue;
		stringstream fields(line);
		Entry entry;
		getline(fields, entry.name, '|');
		getline(fields, entry.work, '|');
		getline(fields, entry.link);
		entry = {trim(entry.name), trim(entry.work), trim(entry.link)};
		if (!entry.name.empty() || !entry.work.empty() || !entry.link.empty())
			sections.back().entries.push_back(entry);
	}
	return sections;
}

void CreditsLayer::addList()
{
	const CCSize view(kListWidth, winSize.height - kListBottom - kListTopMargin);
	const Vec2 origin((winSize.width - kListWidth) / 2, kListBottom);

	// Every line of the list from top to bottom, with the gap above it.
	vector<pair<Node *, float>> rows;
	for (const auto &section : loadSections())
	{
		if (section.entries.empty())
			continue;
		rows.push_back({createText(section.title, 17, BattleUI::kEnemy), rows.empty() ? 8 : 20});
		auto line = LayerColor::create(ccc4(186, 36, 30, 255), 150, 1);
		line->ignoreAnchorPointForPosition(false);
		rows.push_back({line, 3});
		for (const auto &entry : section.entries)
		{
			if (!entry.name.empty())
				rows.push_back({createText(entry.name, 15, BattleUI::kInk), 9});
			if (!entry.work.empty())
				rows.push_back({createText(entry.work, 12, ccc3(96, 72, 52)), entry.name.empty() ? 9 : 1});
			if (!entry.link.empty())
				rows.push_back({createText(entry.link, 11, BattleUI::kOwn), 1});
		}
	}
	float height = 10;
	for (const auto &row : rows)
		height += row.second + row.first->getContentSize().height * row.first->getScaleY();
	height = max(height, view.height);

	auto content = Layer::create();
	content->setContentSize(CCSize(view.width, height));
	float y = height;
	for (const auto &row : rows)
	{
		y -= row.second;
		row.first->setAnchorPoint(Vec2(0.5f, 1));
		row.first->setPosition(Vec2(view.width / 2, y));
		content->addChild(row.first);
		y -= row.first->getContentSize().height * row.first->getScaleY();
	}

	addChild(MenuUI::stretched("menu_board.png", 12, origin.x - 14, origin.y - 9, view.width + 28, view.height + 18));

	auto list = CCScrollView::create(view, content);
	list->setDirection(kCCScrollViewDirectionVertical);
	list->setPosition(origin);
	list->setContentSize(content->getContentSize());
	list->setContentOffset(Vec2(0, view.height - height));
	addChild(list, 1);

	if (height > view.height)
	{
		_scrollBar = LayerColor::create(ccc4(104, 38, 30, 255), 3, view.height * view.height / height);
		addChild(_scrollBar, 2);
		list->setDelegate(this);
		scrollViewDidScroll(list);
	}
	else
	{
		list->setTouchEnabled(false);
	}
}

void CreditsLayer::scrollViewDidScroll(CCScrollView *view)
{
	if (_scrollBar == nullptr)
		return;
	const float viewHeight = view->getViewSize().height;
	const float hidden = view->getContentSize().height - viewHeight;
	const float below = min(max(-view->getContentOffset().y / hidden, 0.0f), 1.0f);
	_scrollBar->setPosition(Vec2(view->getPositionX() + kListWidth - 5,
								 view->getPositionY() + below * (viewHeight - _scrollBar->getContentSize().height)));
}

bool CreditsLayer::init()
{
	RETURN_FALSE_IF(!Layer::init());

	addSprites("MenuUI.plist");
	MenuUI::addBackground(this, 90);
	MenuUI::addTitle(this, "Credits");
	addList();
	addChild(MenuUI::backButton(this, menu_selector(CreditsLayer::onReturnBtn)), 5);

	if (UserDefault::sharedUserDefault()->getBoolForKey("isBGM"))
		SimpleAudioEngine::sharedEngine()->playBackgroundMusic(CREDITS_MUSIC, true);

	return true;
}

void CreditsLayer::onEnterTransitionDidFinish()
{
	Layer::onEnterTransitionDidFinish();
	setKeypadEnabled(true);
}

void CreditsLayer::keyBackClicked()
{
	setKeypadEnabled(false);

	lua_call_func(UiFlowKeys::kCreditsBackToStartMenu);
}

void CreditsLayer::onReturnBtn(Ref *sender)
{
	(void)sender;
	keyBackClicked();
}
