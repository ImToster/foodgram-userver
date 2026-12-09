#pragma once

#include <cstdint>
#include <optional>
#include <utility>

#include <userver/server/request/request_context.hpp>
#include <userver/utils/any_storage.hpp>

namespace foodgram::auth {

inline const userver::utils::AnyStorageDataTag<
    userver::server::request::StorageContext,
    std::optional<std::int64_t>
> kUserId;

inline std::optional<std::int64_t> GetUserId(const userver::server::request::RequestContext& context) {
    return context.GetData(kUserId);
}

inline void SetUserId(userver::server::request::RequestContext& context, std::optional<std::int64_t> user_id) {
    context.SetData(kUserId, std::move(user_id));
}

}  // namespace foodgram::auth
