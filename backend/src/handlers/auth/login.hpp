#pragma once

#include <string_view>

#include <userver/components/component_config.hpp>
#include <userver/components/component_context.hpp>
#include <userver/formats/json/value.hpp>

#include "handlers/common.hpp"

namespace foodgram::auth {
class Jwt;
}

namespace foodgram::handlers::auth {

class Login final : public foodgram::handlers::Common {
public:
    static constexpr std::string_view kName = "handler-login";

    Login(const userver::components::ComponentConfig& config, const userver::components::ComponentContext& context);

    userver::formats::json::Value HandleRequestJsonThrow(
        const userver::server::http::HttpRequest& request,
        const userver::formats::json::Value& request_json,
        userver::server::request::RequestContext& context
    ) const override;

private:
    const foodgram::auth::Jwt& jwt_;
};

}  // namespace foodgram::handlers::auth
