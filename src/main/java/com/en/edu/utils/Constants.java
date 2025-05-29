package com.en.edu.utils;



import java.math.BigDecimal;
import java.math.BigInteger;
import java.nio.file.Paths;
import java.util.regex.Pattern;

public class Constants {
    private Constants() {
    }

    public static final String SLASH = "/";
    public static final String DOT = ".";
    public static final String COLON = ":";
    public static final String SEMICOLON = ";";
    public static final String HYPHEN = "-";
    public static final char CHAR_DOUBLE_QUOTE = '"';
    public static final String SPACE = " ";
    public static final String COMMA = ",";
    public static final String ZERO = "0";
    public static final String OPEN_BRACKET = "[";
    public static final String CLOSE_BRACKET = "]";
    public static final String BLANK = "";
    public static final String ADD = "+";
    public static final String PREFIX_URL = "https://";
    public static final String COMPANY_NAME = "©NSB Corporation. All rights reserved.";
    public static final String PERCENT = "%";
    public static final String UNDERSCORE = "_";
    public static final String CONVERT_STRING = "\\";

    /**
     * LOG LEVEL
     */
    public static final String LOG_LEVEL_DEBUG = "DEBUG";
    public static final String LOG_LEVEL_INFO = "INFO";
    public static final String LOG_LEVEL_WARN = "WARN";
    public static final String LOG_LEVEL_ERROR = "ERROR";
    public static final String LOG_LEVEL_TRACE = "TRACE";

    /**
     * Common
     */
    public static final String JWT_TOKEN_TYPE = "Bearer ";
    public static final String AUTHORIZATION_HEADER = "Authorization";
    public static final String CONTENT_TYPE_REQUEST = "application/json";
    public static final String DATE_FORMAT_YYYY_MM_DD_HH_MM_SS_SSS = "yyyy-MM-dd HH:mm:ss.SSS";
    public static final String DATE_FORMAT_YYYY_MM_DD_HH_MM_SS = "yyyy.MM.dd HH:mm:ss";
    public static final int JAPAN_TIME_ZONE_ID_PLUS_HOURS = 9;
    public static final String DATE_FORMAT_YYYY_MM_DD = "yyyy-MM-dd";

    /**
     * Regex
     */
    public static final String EMAIL_PATTERN = "(?:(?:\\r\\n)?[ \\t])*(?:(?:(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\"(?:[^\\\"\\r\\\\]|\\\\.|(?:(?:\\r\\n)?[ \\t]))*\"(?:(?:\\r\\n)?[ \\t])*)(?:\\.(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\"(?:[^\\\"\\r\\\\]|\\\\.|(?:(?:\\r\\n)?[ \\t]))*\"(?:(?:\\r\\n)?[ \\t])*))*@(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*)(?:\\.(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*))*|(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\"(?:[^\\\"\\r\\\\]|\\\\.|(?:(?:\\r\\n)?[ \\t]))*\"(?:(?:\\r\\n)?[ \\t])*)*\\<(?:(?:\\r\\n)?[ \\t])*(?:@(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*)(?:\\.(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*))*(?:,@(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*)(?:\\.(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*))*)*:(?:(?:\\r\\n)?[ \\t])*)?(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\"(?:[^\\\"\\r\\\\]|\\\\.|(?:(?:\\r\\n)?[ \\t]))*\"(?:(?:\\r\\n)?[ \\t])*)(?:\\.(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\"(?:[^\\\"\\r\\\\]|\\\\.|(?:(?:\\r\\n)?[ \\t]))*\"(?:(?:\\r\\n)?[ \\t])*))*@(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*)(?:\\.(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*))*\\>(?:(?:\\r\\n)?[ \\t])*)|(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\"(?:[^\\\"\\r\\\\]|\\\\.|(?:(?:\\r\\n)?[ \\t]))*\"(?:(?:\\r\\n)?[ \\t])*)*:(?:(?:\\r\\n)?[ \\t])*(?:(?:(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\"(?:[^\\\"\\r\\\\]|\\\\.|(?:(?:\\r\\n)?[ \\t]))*\"(?:(?:\\r\\n)?[ \\t])*)(?:\\.(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\"(?:[^\\\"\\r\\\\]|\\\\.|(?:(?:\\r\\n)?[ \\t]))*\"(?:(?:\\r\\n)?[ \\t])*))*@(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*)(?:\\.(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*))*|(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\"(?:[^\\\"\\r\\\\]|\\\\.|(?:(?:\\r\\n)?[ \\t]))*\"(?:(?:\\r\\n)?[ \\t])*)*\\<(?:(?:\\r\\n)?[ \\t])*(?:@(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*)(?:\\.(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*))*(?:,@(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*)(?:\\.(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*))*)*:(?:(?:\\r\\n)?[ \\t])*)?(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\"(?:[^\\\"\\r\\\\]|\\\\.|(?:(?:\\r\\n)?[ \\t]))*\"(?:(?:\\r\\n)?[ \\t])*)(?:\\.(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\"(?:[^\\\"\\r\\\\]|\\\\.|(?:(?:\\r\\n)?[ \\t]))*\"(?:(?:\\r\\n)?[ \\t])*))*@(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*)(?:\\.(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*))*\\>(?:(?:\\r\\n)?[ \\t])*)(?:,\\s*(?:(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\"(?:[^\\\"\\r\\\\]|\\\\.|(?:(?:\\r\\n)?[ \\t]))*\"(?:(?:\\r\\n)?[ \\t])*)(?:\\.(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\"(?:[^\\\"\\r\\\\]|\\\\.|(?:(?:\\r\\n)?[ \\t]))*\"(?:(?:\\r\\n)?[ \\t])*))*@(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*)(?:\\.(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*))*|(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\"(?:[^\\\"\\r\\\\]|\\\\.|(?:(?:\\r\\n)?[ \\t]))*\"(?:(?:\\r\\n)?[ \\t])*)*\\<(?:(?:\\r\\n)?[ \\t])*(?:@(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*)(?:\\.(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*))*(?:,@(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*)(?:\\.(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*))*)*:(?:(?:\\r\\n)?[ \\t])*)?(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\"(?:[^\\\"\\r\\\\]|\\\\.|(?:(?:\\r\\n)?[ \\t]))*\"(?:(?:\\r\\n)?[ \\t])*)(?:\\.(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\"(?:[^\\\"\\r\\\\]|\\\\.|(?:(?:\\r\\n)?[ \\t]))*\"(?:(?:\\r\\n)?[ \\t])*))*@(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*)(?:\\.(?:(?:\\r\\n)?[ \\t])*(?:[^()<>@,;:\\\\\".\\[\\] \\000-\\031]+(?:(?:(?:\\r\\n)?[ \\t])+|\\Z|(?=[\\[\"()<>@,;:\\\\\".\\[\\]]))|\\[([^\\[\\]\\r\\\\]|\\\\.)*\\](?:(?:\\r\\n)?[ \\t])*))*\\>(?:(?:\\r\\n)?[ \\t])*))*)?;\\s*)";
    public static final String ADDRESS_CONTRACT_PATTERN = "(0x)([0-9a-zA-Z]{40})\\b";
    /**
     * Sign in
     */
    public static final int NONCE_LIMIT = 10000;

    /**
     * Percent in NodeJS
     */
    public static final Integer PERCENT_RATE = 10;

    /**
     * Aws
     */
    public static final String HTTPS_STRING = "https://";
    public static final String HTTP_STRING = "http://";
    public static final String S3_AMAZONAWS_DOT_COM = ".s3.amazonaws.com";
    public static final String DOT_S3 = ".s3";
    public static final String AWS_DOT_COM = ".amazonaws.com";
    public static final String AWS_STORAGE_LOCAL_PATH = Paths.get(System.getProperty("user.home"), "nft/AWS").toString();
    public static final String AWS_STORAGE_LOCAL_FOLDER = AWS_STORAGE_LOCAL_PATH + SLASH;
    public static final String AWS_PRODUCT_IMAGE_FOLDER = "photo/product/";
    public static final String AWS_PRODUCT_METAMASK_IMAGE_FOLDER = "photo/product/metamask/";
    public static final String AWS_USER_PROFILE_IMAGE_FOLDER = "photo/user/profile/";
    public static final String AWS_BANNER_IMAGE_FOLDER = "photo/banner/";
    public static final String AWS_ADS_IMAGE_FOLDER = "photo/ads/";
    public static final String AWS_PRODUCT_VIDEO_FOLDER = "video/";
    public static final String AWS_PRODUCT_AUDIO_FOLDER = "audio/";
    public static final String AWS_PRODUCT_SPECIAL_FOLDER = "special_video/";
    public static final String AWS_CATEGORY_IMAGE_FOLDER = "photo/category/";
    public static final String AWS_CREATOR_IMAGE_FOLDER = "photo/creator/";
    public static final String AWS_FIGHTER_IMAGE_FOLDER = "photo/fighter/";
    public static final String AWS_SPONSOR_IMAGE_FOLDER = "photo/sponsor/";
    public static final String AWS_TOURNAMENT_IMAGE_FOLDER = "photo/tournament/";
    public static final String AWS_MATCH_IMAGE_FOLDER = "photo/match/";
    public static final String AWS_NEWS_IMAGE_FOLDER = "photo/news/";
    public static final String AWS_PRODUCT_SHOP_IMAGE_FOLDER = "photo/product_shop/";
    public static final String AWS_AIRDROP_IMAGE_FOLDER = "photo/airdrop/";
    public static final String AWS_TYPE_SPORT_IMAGE_FOLDER = "photo/type_sport/";

    /**
     * Web3j
     */
    public static final String WEB3J_STATUS_SUCCESS = "0x1";
    public static final String WEB3J_STATUS_FAIL = "0x0";
    public static final String TOKEN_REGEX = "0x";
    public static final BigInteger GAS_LIMIT = BigInteger.valueOf(300_000);
    public static final BigDecimal LIMIT_BALANCE_OF_WALLET = BigDecimal.valueOf(0.05);
    public static final BigInteger BLOCK_CONFIRM_LIMIT = BigInteger.valueOf(3);
    public static final String MESSAGE_VERIFY_SIGNATURE = "I am signing my one-time nonce: ";
    public static final String USER_AGENT_GAS_PRICE_DATA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/54.0.2840.99 Safari/537.36";
    public static final String USER_AGENT = "user-agent";
    public static final String TOKEN_TIMEOUT_REGEX = "Transaction receipt was not generated after 600 seconds for transaction";
    public static final String ERROR_BID_PRICE_IS_SMALL_OR_WALLET_NOT_ENOUGH = "User bid product with small price or user wallet has not enough money";
    public static final String ERROR_TRANSACTION_DROP_AND_REPLACE_MESSAGE = "Invalid response received: 503; internal service failure";
    public static final String NODE_JS_GET_BALANCE_ENDPOINT = "balance/";
    public static final String NODE_JS_WITHDRAW_MONEY_ENDPOINT = "withdraw/";
    public static final String NODE_JS_CHECK_TOKEN_OWNER = "owner/";
    public static final String NODE_JS_CHECK_USDT_BALANCE = "getBalanceUSDTToken/";
    public static final String NODE_JS_CHECK_WETH_BALANCE = "weth_balance/";
    public static final String NODE_JS_CHECK_TOKEN_OWNED = "token_of_owner/";
    public static final String NODE_JS_MINT_TOKEN = "mint_nft";
    public static final String NODE_JS_SET_METADATA_TOKEN = "setMetadataToToken";
    public static final String NODE_JS_GACHANFT_TRANSACTION_TOKEN = "tryGachaTransaction";
    public static final String NODE_JS_AIRDROP_NFT_TOKEN = "batchTransferTokenERC721";
    public static final String NODE_JS_UN_LOCK_WETH_BID_NFT = "unlockWeth";
    public static final String NODE_JS_GET_CHAIN_ID = "getChainID";
    public static final String NODE_JS_GET_NEW_OWNER_NFT = "getNewOwnerOfNft";
    public static final String NODE_JS_GET_HISTORY_ODER_NFT = "getScanBuyNftInfos";
    public static final String NODE_JS_OPEN_AUCTION_BID_NFT = "openAuction";
    public static final String NODE_JS_CREATE_TOKEN = "create_nft";
    public static final String NODE_JS_CHECK_MULTIPLE_TRANSACTION_STATUS = "checkMultipleTransactionStatus";
    public static final String NODE_JS_SEND_NFT = "send_nft";
    public static final String NODE_JS_VERIFY_SIGN = "verify_sign";
    public static final String NODE_JS_SEND_ETH = "send_eth";
    public static final String NODE_JS_SEND_USDT = "sendUSDTToken";
    public static final String NODE_JS_SEND_WETH = "send_weth";
    public static final String NODE_JS_WRAP_ETH = "wrap_eth";
    public static final String NODE_JS_UNWRAP_ETH = "unwrap_eth";
    public static final String NODE_JS_VERIFY_OFFER = "verify_offer";
    public static final String NODE_JS_CONFIRM_AUTION = "confirm_auction";
    public static final String NODE_JS_LOCK_PML = "locker/lock_pml";
    public static final String NODE_JS_GET_FEE_GAS_ETH = "etm_send_eth";
    public static final String NODE_JS_GET_FEE_GAS_USDT = "etmSendUSDTToken";
    public static final String NODE_JS_GET_FEE_GAS_METADATA = "etm_set_metadata";
    public static final Pattern IGNORE_CASE_ADDRESS_PATTERN = Pattern.compile("(?i)^(0x)?[0-9a-f]{40}$");
    public static final Pattern LOWER_CASE_ADDRESS_PATTERN = Pattern.compile("^(0x)?[0-9a-f]{40}$");
    public static final Pattern UPPER_CASE_ADDRESS_PATTERN = Pattern.compile("^(0x)?[0-9A-F]{40}$");
    public static final String ETH_TO_YJP_RATE_URL = "https://api.coingecko.com/api/v3/coins/markets?vs_currency=jpy&ids=ethereum";
    public static final String USDT_TO_JPY_RATE_URL = "https://api.coingecko.com/api/v3/coins/markets?vs_currency=jpy&ids=tether";
    public static final String USD_TO_ETH_RATE_URL = "https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=ethereum";
    public static final String EURO_TO_ETH_RATE_URL = "https://api.coingecko.com/api/v3/coins/markets?vs_currency=eur&ids=ethereum";
    public static final String KRW_TO_ETH_RATE_URL = "https://api.coingecko.com/api/v3/coins/markets?vs_currency=krw&ids=ethereum";

    /**
     * Product interaction
     */
    public static final Integer PRODUCT_INTERACTION_ACTION_COUNT_INIT = 0;
    public static final Integer PRODUCT_HEAT_IT_DAY_LIMIT = 10;
    public static final int PRODUCT_HEAT_IT_ACTION_COUNT_PLUS_PER_TIME = 1;

    /**
     * Product
     */
    public static final String PRODUCT_STATUS_PROPERTIES = "Product status";
    public static final String PRODUCT_CURRENCY_PROPERTIES = "Product currency";
    public static final String PRODUCT_SALE_TYPE_PROPERTIES = "Product sale type";
    public static final String PRODUCT_DISPLAY_STATUS = "Product display status";
    public static final String NTF_TOKEN = "RAKUZA";
    public static final String PRODUCT_FILTER_SORT = "Sort";
    public static final String PRODUCT_FILTER_IMAGE_TYPE = "Image type";
    public static final String PRODUCT_FILTER_CATEGORY = "Category";
    public static final String PRODUCT_EVENT = "Event";
    public static final String PRODUCT_BID_STATUS = "Bid status";
    public static final Integer PRODUCT_BID_MODIFY_CHECK_TIME_PLUS_MINUTES = 30;
    public static final Integer PRODUCT_BID_CHECK_CURRENT_WITH_START_TIME_MINUTES = 10;
    public static final Integer PRODUCT_BID_CHECK_LAST_MINUTES_OF_END_TIME = 10;
    public static final Integer PRODUCT_BID_HISTORY_PLUS_SECOND_CREATED_LAST_MINUTES = 20;
    public static final String PRODUCT_RESELL_ERROR_APPROVE_NFT = "Product can not resell because of approve NFT transaction failed";
    public static final String PRODUCT_RESELL_ERROR_TRANSFER_MONEY = "Product can not resell because of transfer money transaction failed";
    public static final String PRODUCT_RESELL_ERROR_SEND_MONEY_TO_USER = "Product resell error, can not send money to user request resell";
    public static final String PRODUCT_RESELL_TRANSACTION_ERROR_SEND_MONEY_TO_USER = "Product resell error, send money to seller transaction status is fail";
    public static final String PRODUCT_OFFER_WITHDRAW_MONEY_APPROVE_FAIL = "Product offer error, withdraw money transaction status is fail";
    public static final String PRODUCT_OFFER_ERROR_TRANSFER_MONEY = "Product can not offer because of transfer money transaction failed";
    public static final String PRODUCT_OFFER_USER_NOT_HAVE_ENOUGH_MONEY = "Product offer error, user not have enough money";
    public static final String PRODUCT_RESELL_FAIL_BY_OFFER_SUCCESS = "User offer success this product then set product resell to fail";
    public static final String PRODUCT_OF_ADMIN_DISPLAY_OWNER_NAME = "Admin";
    public static final BigDecimal PRODUCT_OFFER_COMMISSION_FEE_MULTIPLY = BigDecimal.valueOf(1.5);
    public static final Integer PRODUCT_BID_MINUTES_CAN_NOT_CANCEL = 10;
    public static final String PRODUCT_EXCHANGE_OWNER_ERROR_CHECK_TOKEN_OWNER = "Product exchange owner error, invalid token owner";
    public static final String PRODUCT_EXCHANGE_OWNER_APPROVE_FOR_ALL_ERROR = "Validate approve for all failed";
    public static final String PRODUCT_CHILD_EXCHANGE_OWNER_ERROR = "Exchange owner product child failed";
    public static final String PRODUCT_EXCHANGE_OWNER_NOT_ENOUGHT_CHILD_PRODUCT_ERROR = "Exchange owner product not enough child product";
    public static final String PRODUCT_EXCHANGE_OWNER_ERROR_APPROVE_NFT = "Product can not exchange owner because of approve NFT transaction failed";
    public static final int HOURS_ADD_TO_CHECK_NEW_PRODUCT = 48;
    public static final BigDecimal PRODUCT_RESELL_AUCTION_COMMISSION_FEE_MULTIPLY = BigDecimal.valueOf(3);
    public static final String PRODUCT_RESELL_AUCTION_ERROR_TRANSFER_MONEY = "Product resell auction error because of transfer money transaction failed";
    public static final String PRODUCT_AUCTION_FAIL_BECAUSE_TRANSFER_TOKEN_FAIL = "Product auction fail because of transfer token is fail";
    public static final String PRODUCT_AUCTION_FAIL_BECAUSE_WITHDRAW_TOKEN_FAIL = "Product auction fail because of withdraw money is fail";
    public static final String PRODUCT_RARE_TEXT = "希少";

    /**
     * Sort
     */
    public static final String SORT_OLDEST_TO_NEWEST = "OLDEST_TO_NEWEST";
    public static final String SORT_NEWEST_TO_OLDEST = "NEWEST_TO_OLDEST";
    public static final String SORT_PRICE_LOW = "SORT_PRICE_LOW";
    public static final String SORT_PRICE_HIGH = "SORT_PRICE_HIGH";
    public static final String SORT_TICKET_LOW = "SORT_TICKET_LOW";
    public static final String SORT_TICKET_HIGH = "SORT_TICKET_HIGH";
    public static final String SORT_NAME_LOW = "SORT_NAME_LOW";
    public static final String SORT_NAME_HIGH = "SORT_NAME_HIGH";
    public static final String SORT_PRICE_YEN_LOW = "SORT_PRICE_YEN_LOW";
    public static final String SORT_PRICE_YEN_HIGH = "SORT_PRICE_YEN_HIGH";
    public static final String SORT_CREATED_AT_LOW = "SORT_CREATED_AT_LOW";
    public static final String SORT_CREATED_AT_HIGH = "SORT_CREATED_AT_HIGH";
    public static final String SORT_LEVEL_AT_LOW = "SORT_LEVEL_AT_LOW";
    public static final String SORT_LEVEL_AT_HIGH = "SORT_LEVEL_AT_HIGH";
    public static final String SORT_UPDATED_AT = "SORT_UPDATED_AT";
    public static final String SORT_ASC = "ASC";
    public static final String SORT_DESC = "DESC";

    /**
     * Email
     */
    public static final String URL_RESET_PASS_ADMIN = "/reset-pass?token=";
    public static final String URL_MARKET_PLACE_DETAIL = "/market-place/detail/";
    public static final String URL_ADMIN_DISTRIBUTION = "/bet/japan/sponsors/tournament-match?status=processing&companyId=";
    public static final String URL_HOME_PAGE_HISTORY = "/my-page/history?tabActive=4";
    public static final String URL_HOME_PAGE_HISTORY_WITHDRAWAL = "/my-page/history?tabActive=4&tabChildActive=WITHDRAWAL";
    public static final String URL_LOGIN_SPONSOR = "/sponsor/login";
    public static final String EMAIL_SEND_FROM_NAME = "ebetinfo";
    public static final String TEMPLATE_EMAIL_RESET_PASSWORD = "forgot_password_form";
    public static final String TEMPLATE_EMAIL_CREATE_SPONSOR = "mail_admin_create_sponsor";
    public static final String TEMPLATE_REGISTER_SPONSOR = "mail_register_sponsor"; // (スポンサー用) スポンサー登録が出来た通知メール
    public static final String TEMPLATE_CHANGE_PASSWORD_SPONSOR = ""; // (スポンサー用) スポンサーにパスワード変更完了通知のメール
    public static final String TEMPLATE_REQUEST_SPONSOR_TOURNAMENT = "mail_sponsor_create_sponsor"; // (スポンサー用) スポンサーリクエストを承認するメール
    public static final String TEMPLATE_ADMIN_CHECK_SPONSOR_PAYMENT_TOURNAMENT = "mail_admin_check_sponsor_register_payment"; // ３.管理者へのスポンサーリクエストメール
    public static final String TEMPLATE_ADMIN_UPDATE_APPROVED_PAYMENT_SPONSOR = "mail_update_status_approved_payment_sponsor"; // 4.スポンサーリクエストを承認するメール
    public static final String TEMPLATE_ADMIN_UPDATE_APPROVED_INVOICE_SPONSOR = "mail_update_status_approved_invoice_sponsor"; // 25.スポンサーの請求書を確認済み
    public static final String TEMPLATE_SPONSOR_PAYMENT_SUCCESS = "mail_payment_sponsor_success"; // 22. スポンサー登録完了のお知らせ
    public static final String TEMPLATE_ADMIN_UPDATE_REJECTED_SPONSOR_PAYMENT = "mail_update_status_rejected_payment_sponsor";
    public static final String TEMPLATE_ADMIN_DISTRIBUTION = "mail_sponsor_mandate_money";
    public static final String TEMPLATE_REJECT_REQUEST_SPONSOR = ""; // (スポンサー用) スポンサー申請は不承認のメール
    public static final String TEMPLATE_CREATE_TOURNAMENT = "mail_create_tournament";
    public static final String TEMPLATE_USER_REGISTER_AIRDROP = "mail_user_register_airdrop";
    public static final String TEMPLATE_CANCELLED_TRANSFERRED_MATCH_USER = "mail_admin_cancelled_match_user";
    public static final String TEMPLATE_CANCELLED_TRANSFERRED_MATCH_SPONSOR = "mail_admin_cancelled_match_sponsor";
    public static final String TEMPLATE_USER_PAYMENT_TICKET = "mail_user_payment_ticket";
    public static final String TEMPLATE_ADMIN_SENDER_NFT_AIRDROP_FOR_USER = "mail_admin_sender_airdrop_nft_for_user";
    public static final String TEMPLATE_USER_ORDER = "mail_user_order";
    public static final String TEMPLATE_USER_PAYMENT_NFT = "mail_user_payment_nft";
    public static final String TEMPLATE_USER_GACHA = "mail_user_gacha";
    public static final String TEMPLATE_CREATE_MATCH = "mail_create_match";
    public static final String TEMPLATE_USER_WITHDRAWAL = "mail_user_withdrawal";
    public static final String TEMPLATE_USER_BET = "mail_user_bet";
    public static final String TEMPLATE_USER_WIN_BET = "mail_user_win_bet";
    public static final String TEMPLATE_USER_MULTI_WIN_BET = "mail_user_multi_win_bet";
    public static final String TEMPLATE_ADMIN_VERIFY_SPONSOR = ""; // (管理者用) 管理者へのスポンサーリクエストメール
    public static final String TEMPLATE_REGISTER_USER = ""; // (ユーザー用) ユーザー登録通知のメール
    public static final String TEMPLATE_CONFIRM_BET_SLIP_USER = ""; // (ユーザー用) ユーザーがベットスリップを確認したメール
    public static final String TEMPLATE_RESULT_BET_USER = ""; // (ユーザー用) 大会・試合の結果を通知するメール
    public static final String TEMPLATE_SEND_ITEM_NFT = ""; // (ユーザー用) ガチャで獲得したNFTアイテムを通知するメール
    public static final String TEMPLATE_REGISTER_AIRDROP_USER = ""; // (ユーザー用) Airdropへ登録するユーザーに通知するメール
    public static final String TEMPLATE_ORDER_SHOP_PRODUCT_USER_DELIVERY = "mail_update_status_order_delivery_user"; // (ユーザー用) グッズ販売サービスで注文するユーザーに通知するメール
    public static final String TEMPLATE_ORDER_SHOP_PRODUCT_USER_SUCCESS = "mail_update_status_order_success_user";
    public static final String TEMPLATE_ORDER_SHOP_PRODUCT_USER_PAID = "mail_update_status_order_paid_user";
    public static final String TEMPLATE_ORDER_SHOP_PRODUCT_USER_FAIL = "mail_update_status_order_fail_user";
    public static final String TEMPLATE_SEND_INQUIRY_EMAIL = "mail_send_inquiry_user";
    public static final String TEMPLATE_VERIFY_EMAIL_USER = "mail_verify_user";

    // TITLE
    public static final String TITLE_SPONSOR_PAYMENT = "【esports-bet】スポンサーリクエスト発生の通知";
    public static final String TITLE_ADMIN_REGISTER_SPONSOR = "【通知】【esports-bet】 スポンサーアカウントの作成完了";
    public static final String TITLE_REGISTER_SPONSOR = "【esports-bet】スポンサー登録のご確認";
    public static final String TITLE_SPONSOR_FORGOT_PASS = "【重要】【esports-bet】 パスワードリセットのご案内";
    public static final String TITLE_CREATE_TOURNAMENT = "【重要】【esports-bet】【勝敗予想】";
    public static final String TITLE_APPROVED_PAYMENT_SPONSOR = "【承認通知】【esports-bet】スポンサー申請が承認されました";
    public static final String TITLE_APPROVED_INVOICE_SPONSOR = "【確認通知】【esports-bet】スポンサーの請求書を確認済み";
    public static final String TITLE_REJECT_SPONSOR = "【不承認通知】【esports-bet】あなたのスポンサー申請は不承認となりました";
    public static final String TITLE_ADMIN_DISTRIBUTION = "【esports-bet】アドミンに任せるのお知らせ";
    public static final String TITLE_SPONSOR_PAYMENT_SUCCESS = "【esports-bet】スポンサー登録完了のお知らせ";
    public static final String TITLE_VERIFY_EMAIL_USER = "【重要】【esports-bet】メール認証のご案内";
    public static final String TITLE_SEND_INQUIRY_USER = "新しいお問い合わせがあります";
    public static final String TITLE_USER_REGISTER_AIRDROP = "【esports-bet】【NFTマーケットプレイス】エアドロップイベントへのご参加確認";
    public static final String TITLE_CANCELLED_TRANSFERRED_MATCH_USER = "  【重要】【esports-bet】対戦カードキャンセルのお知らせとチケットの返還について";
    public static final String TITLE_CANCELLED_TRANSFERRED_MATCH_ADMIN = "【重要】【esports-bet】キャンセルとスポンサー返金のお知らせ";
    public static final String TITLE_USER_GACHA = "【esports-bet】【NFTマーケットプレイス】特別なNFTアイテム獲得のお知らせ";

    public static final String TITLE_ADMIN_SENDER_NFT_AIRDROP_FOR_USER = "【esports-bet】【NFTマーケットプレイス】エアドロップのNFT受け取りのお知らせ";
    public static final String TITLE_USER_ORDER = "【esports-bet】【グッズ販売】ご注文の商品が発送されました。注文番号：";
    public static final String TITLE_USER_PAYMENT_TICKET = "【esports-bet】チケット購入完了のお知らせ";
    public static final String TITLE_ADMIN_STATUS_ORDER_SUCCESS = "【esports-bet】【グッズ販売】ご注文の商品がお手元に届きました。注文番号：";
    public static final String TITLE_USER_PAYMENT_NFT = "【esports-bet】【NFTマーケットプレイス】NFTアイテム購入完了のお知らせ";
    public static final String TITLE_USER_BET = "【重要】【esports-bet】【勝敗予想】ベッティング確認メール";
    public static final String TITLE_USER_WIN_BET = "【esports-bet】【勝敗予想】ベット優勝のお知らせ";
    public static final String TITLE_USER_MULTI_WIN_BET = "【esports-bet】【勝敗予想】マルチベット優勝のお知らせ";
    public static final String TITLE_USER_WITHDRAWAL = "【esports-bet】出金手続き完了のお知らせ";

    /**
     * Master data
     */
    public static final String MASTER_DATA_NAME_PROPERTIES = "Master data name";

    /**
     * Maintenance
     */
    public static final String MAINTENANCE_NAME_PROPERTIES = "Maintenance name";

    /**
     * Redis
     */
    public static final String PRODUCT_HEAT_IT_REDIS_REGEX = "Product heat it on ";
    public static final String PRODUCT_HEAT_IT_WITH_USER_REDIS_REGEX = "Product heat it with product id %s and user id %s";

    /**
     * Api
     */
    public static final String API_ADMIN_URL_REGEX = "/api/v1/admin";
    public static final String JWT_CLAIM_KEY_IS_ADMIN_API = "isAdminApi";
    public static final String JWT_ERROR_REGEX = "ERROR_JWT";

    public static final Integer TYPE_SUPER_ADMIN = 0;
    public static final Integer TYPE_SUB_ADMIN = 1;
    public static final Integer TYPE_USER = 2;
    public static final Integer TYPE_SPONSOR = 3;
    public static final Integer VERIFY_EMAIL_LEVE_1 = 1;
    public static final Integer VERIFY_PHONE_LEVEL_2 = 2;
    public static final Integer VERIFY_LEVEL_3 = 3;

    public static final String CNT_SUCCESS = "SUCCESS";
    public static final String CNT_FAIL = "FAIL";

    public static final int ACTIVE = 0;
    public static final int DELETED = 1;

    /**
     * Rarity gachar
     */
    public static final String NORMAL = "50";
    public static final String RARE = "30";
    public static final String SUPER_RARE = "10";
    public static final String EPIC = "7";
    public static final String LEGENDARY = "3";

    public static final String TICKET_NUMBER = "";

    public static final String MESSAGE_SPONSOR_CANCELLED_TRANSFERRING = "3 営業日以内に返金します。";
    public static final String MESSAGE_SPONSOR_REJECTED = "申し訳ございませんが、今回は支払いリクエストはお受けできません。";
    public static final Double ODDS_MIN = 1.01d;
    public static final Double ODDS_FREE = 0d;
    public static final Double ODDS = 1d;

    public static final int LEVEL1 = 1;
    public static final int LEVEL2 = 2;
    public static final int LEVEL3 = 3;

    /**
     * AirDrop
     */
    public static final String ERROR_SERVER_AIRDROP = "500_NODEJS_BATCH_TRANSFER_TOKEN_ERC721_AIRDROP";

    public static final Integer ODDS_MULTI = 27;

    public static final int MAX_TICKET = 999_999_999;

    public static final String CNT_DEPOSIT = "P";
    public static final String CNT_WITHDRAWAL = "W";

    public static final String CNT_LION_GATEWAY = "LGW";
    public static final String CNT_CRYPTO = "CRT";
    public static final String CNT_VERSION_JA = "JA";
    public static final String CNT_VERSION_GL = "GL";

    public static final int CNT_TRANS_ERROR = 0;
    public static final int CNT_TRANS_SUCCESS = 1;
    public static final int CNT_TRANS_FAIL = 2;
    public static final int CNT_TRANS_PENDING = 3;

    public static final Double CNT_PERCENT_NORMAL = 0.5; //50%
    public static final Double CNT_PERCENT_RARE = 0.3; //30%
    public static final Double CNT_PERCENT_SUPER_RARE = 0.1; //10%
    public static final Double CNT_PERCENT_EPIC = 0.07; //7%
    public static final Double CNT_PERCENT_LEGENDARY = 0.03; //3%

    // Payment Echelon
    public static final String PAYMENT_TYPE_PAYIN = "P";
    public static final String PAYMENT_TYPE_PAYOUT = "W";
    public static final String PAYMENT_METHOD = "ECL";
    public static final String JA_VERSION = "JA";
    public static final String GL_VERSION = "GL";

    public static final String DEPOSIT_ECHELON = "DEPOSIT_ECL";

    public static final String WITHDRAWAL_ECL = "WITHDRAWAL_ECL";

    public static final String ECL_STATUS_SUCCESS  = "SUCCESS";

    public static final String ECL_STATUS_FAILED = "FAILED";

    public static final String X_API_VESION= "X-API-Version";

    public static final String X_API_VESION_VALUE= "2";

}

