--
-- Hook for GameLayer
--
hook = {}

function hook.registerHandle(target, handler)
    target:registerScriptHandler(function(event)
        -- invoke handler
        handler(target)
    end)
end

function hook.registerInitHandlerOnly(target)
    if not target.init then
        log('Not found function target:init()')
        return
    end

    target:registerScriptHandler(function(event)
        -- First, so that an error in init() can't make it run a second time
        target:unregisterScriptHandler()
        target:init()
    end)
end
