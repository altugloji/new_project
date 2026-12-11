#ifndef __INC_METIN_II_GAME_DESC_H__
#define __INC_METIN_II_GAME_DESC_H__

#include "../../common/stl.h"
#include "constants.h"
#include "input.h"

#define MAX_ALLOW_USER                  4096
#define MAX_INPUT_LEN			65536

#define HANDSHAKE_RETRY_LIMIT		32

class CInputProcessor;

enum EDescType
{
	DESC_TYPE_ACCEPTOR,
	DESC_TYPE_CONNECTOR
};

class CLoginKey
{
	public:
		CLoginKey(DWORD dwKey, LPDESC pkDesc) : m_dwKey(dwKey), m_pkDesc(pkDesc)
		{
			m_dwExpireTime = 0;
		}

		void Expire()
		{
			m_dwExpireTime = get_dword_time();
			m_pkDesc = nullptr;
		}

		operator DWORD() const
		{
			return m_dwKey;
		}

		DWORD   m_dwKey;
		DWORD   m_dwExpireTime;
		LPDESC  m_pkDesc;
};


class DESC
{
	public:
		EVENTINFO(desc_event_info)
		{
			LPDESC desc;

			desc_event_info()
			: desc(nullptr)
			{
			}
		};

	public:
		DESC();
		virtual ~DESC();

		virtual BYTE		GetType() { return DESC_TYPE_ACCEPTOR; }
		virtual void		Destroy();
		virtual void		SetPhase(int _phase);

		void			FlushOutput();

		bool			Setup(LPFDWATCH _fdw, socket_t _fd, const struct sockaddr_in & c_rSockAddr, DWORD _handle, DWORD _handshake);

		socket_t		GetSocket() const	{ return m_sock; }
		const char *	GetHostName() const { return m_stHost.c_str(); }
		WORD			GetPort() const { return m_wPort; }

		void			SetP2P(const char * h, WORD w, BYTE b) { m_stP2PHost = h; m_wP2PPort = w; m_bP2PChannel = b; }
		const char *	GetP2PHost() const { return m_stP2PHost.c_str();	}
		WORD			GetP2PPort() const		{ return m_wP2PPort; }
		BYTE			GetP2PChannel() const	{ return m_bP2PChannel;	}

		template<typename T, std::enable_if_t<utils::IsRawV<T>>* = nullptr>
		void BufferedPacket(const T& c_pvData) {
			BufferedPacket(&c_pvData, sizeof(T));
		}
		template<typename C, std::enable_if_t<utils::IsContiguousV<C>>* = nullptr>
		void BufferedPacket(const C& v) {
			BufferedPacket(v.data(), v.size() * sizeof(typename C::value_type));
		}

		template<typename T, std::enable_if_t<utils::IsRawV<T>>* = nullptr>
		void Packet(const T& c_pvData) {
			Packet(&c_pvData, sizeof(T));
		}
		template<typename C, std::enable_if_t<utils::IsContiguousV<C>>* = nullptr>
		void Packet(const C& v) {
			Packet(v.data(), v.size() * sizeof(typename C::value_type));
		}

		template<typename T, std::enable_if_t<utils::IsRawV<T>>* = nullptr>
		void LargePacket(const T& c_pvData) {
			LargePacket(&c_pvData, sizeof(T));
		}
		template<typename C, std::enable_if_t<utils::IsContiguousV<C>>* = nullptr>
		void LargePacket(const C& v) {
			LargePacket(v.data(), v.size() * sizeof(typename C::value_type));
		}

		template<typename T, std::enable_if_t<utils::IsRawV<T>>* = nullptr>
		void RawPacket(const T& c_pvData) {
			RawPacket(&c_pvData, sizeof(T));
		}
		template<typename C, std::enable_if_t<utils::IsContiguousV<C>>* = nullptr>
		void RawPacket(const C& v) {
			RawPacket(v.data(), v.size() * sizeof(typename C::value_type));
		}

		void			BufferedPacket(const void * c_pvData, int iSize);
		void			Packet(const void * c_pvData, int iSize);
		void			LargePacket(const void * c_pvData, int iSize);

		int			ProcessInput();		// returns -1 if error
		int			ProcessOutput();	// returns -1 if error

		CInputProcessor	*	GetInputProcessor() const { return m_pInputProcessor; }

		DWORD			GetHandle() const	{ return m_dwHandle; }
		LPBUFFER		GetOutputBuffer() const { return m_lpOutputBuffer; }

		void			BindAccountTable(TAccountTable * pTable);
		TAccountTable &		GetAccountTable()	{ return m_accountTable; }

		void			BindCharacter(LPCHARACTER ch);
		LPCHARACTER		GetCharacter() const { return m_lpCharacter; }

		bool			IsPhase(int phase) const	{ return m_iPhase == phase ? true : false; }

#ifdef ENABLE_BUFFER_SECURITY
		bool			CheckPacketRate();
		DWORD			GetConnectTime() const { return m_dwConnectTime; }
#endif

		const struct sockaddr_in & GetAddr() const { return m_SockAddr;	}

		void			Log(const char * format, ...) const;

		void			StartHandshake(DWORD _dw);
		void			SendHandshake(DWORD dwCurTime, long lNewDelta);
		bool			HandshakeProcess(DWORD dwTime, long lDelta, bool bInfiniteRetry=false);
		bool			IsHandshaking() const;

		DWORD			GetHandshake() const	{ return m_dwHandshake; }
		DWORD			GetItemPickupSequence() const { return m_dwItemPickupSequence; }
		void			ResetItemPickupSequence() { m_dwItemPickupSequence = 0; }
		void			SetItemPickupSequence(DWORD sequence) { m_dwItemPickupSequence = sequence; }
		void			AdvanceItemPickupSequence() { ++m_dwItemPickupSequence; }
		DWORD			GetClientTime() const;


		BYTE			GetEmpire() const;

		// for p2p
		void			SetRelay(const char * c_pszName);
		bool			DelayedDisconnect(int iSec);
		void			DisconnectOfSameLogin();

		void			SetAdminMode();
		bool			IsAdminMode() const;

		void			SetPong(bool b);
		bool			IsPong() const;


		void			SendLoginSuccessPacket();

		void			SetPanamaKey(DWORD dwKey)	{m_dwPanamaKey = dwKey;}
		DWORD			GetPanamaKey() const		{ return m_dwPanamaKey; }

		void			SetLoginKey(DWORD dwKey);
		void			SetLoginKey(CLoginKey * pkKey);
		DWORD			GetLoginKey() const;

		void			AssembleCRCMagicCube(BYTE bProcPiece, BYTE bFilePiece);

		void			SetClientVersion(const char * c_pszTimestamp) { m_stClientVersion = c_pszTimestamp; }
		const char *		GetClientVersion() const { return m_stClientVersion.c_str(); }

		bool			isChannelStatusRequested() const { return m_bChannelStatusRequested; }
		void			SetChannelStatusRequested(bool bChannelStatusRequested) { m_bChannelStatusRequested = bChannelStatusRequested; }
#ifdef ENABLE_CLIENTLESS_HANDSHAKE_TRAP
		bool			IsClientlessTrap() const { return m_bClientlessTrap; }
		void			SetClientlessTrap(bool b) { m_bClientlessTrap = b; }
#endif

	protected:
		void			Initialize();

	protected:
		CInputProcessor *	m_pInputProcessor;
		CInputClose		m_inputClose;
		CInputHandshake	m_inputHandshake;
		CInputLogin		m_inputLogin;
		CInputMain		m_inputMain;
		CInputDead		m_inputDead;
		CInputAuth		m_inputAuth;

		LPFDWATCH		m_lpFdw;
		socket_t		m_sock;
		int				m_iPhase;
		DWORD			m_dwHandle;

		std::string		m_stHost;
		WORD			m_wPort;
		time_t			m_LastTryToConnectTime;

		LPBUFFER		m_lpInputBuffer;
		int				m_iMinInputBufferLen;

		DWORD			m_dwHandshake;
		DWORD			m_dwHandshakeSentTime;
		int				m_iHandshakeRetry;
		DWORD			m_dwClientTime;
		bool			m_bHandshaking;
		DWORD			m_dwItemPickupSequence{};

		LPBUFFER		m_lpBufferedOutputBuffer;
		LPBUFFER		m_lpOutputBuffer;

#ifdef ENABLE_BUFFER_SECURITY
		DWORD			m_dwConnectTime{};
		DWORD			m_dwPacketTick{};
		int				m_iPacketCounter{};
#endif

		LPEVENT			m_pkPingEvent;
		LPCHARACTER		m_lpCharacter;
		TAccountTable		m_accountTable;

		struct sockaddr_in	m_SockAddr;

		FILE *			m_pLogFile;
		std::string		m_stRelayName;

		std::string		m_stP2PHost;
		WORD			m_wP2PPort;
		BYTE			m_bP2PChannel;

		bool			m_bAdminMode;
		bool			m_bPong;


		CLoginKey *		m_pkLoginKey;
		DWORD			m_dwLoginKey;
		DWORD			m_dwPanamaKey;

		BYTE                    m_bCRCMagicCubeIdx;
		DWORD                   m_dwProcCRC;
		DWORD                   m_dwFileCRC;
		bool			m_bHackCRCQuery;

		std::string		m_stClientVersion;

		std::string		m_Login;
#if defined(__BL_MULTI_LANGUAGE_PREMIUM__)
		std::string		m_CountryName;
#endif
		int				m_outtime;
		int				m_playtime;
		int				m_offtime;

		bool			m_bDestroyed;
		bool			m_bChannelStatusRequested;
#ifdef ENABLE_CLIENTLESS_HANDSHAKE_TRAP
		bool			m_bClientlessTrap;
#endif


	public:
		LPEVENT			m_pkDisconnectEvent;

	public:
		void SetLogin( const std::string & login ) { m_Login = login; }
		void SetLogin( const char * login ) { m_Login = login; }
		const std::string& GetLogin() { return m_Login; }
#if defined(__BL_MULTI_LANGUAGE_PREMIUM__)
		void SetCountryName(const char* name) { m_CountryName = name; }
		const std::string& GetCountryName() const { return m_CountryName; }
#endif

		void SetOutTime( int outtime ) { m_outtime = outtime; }
		void SetOffTime( int offtime ) { m_offtime = offtime; }
		void SetPlayTime( int playtime ) { m_playtime = playtime; }

		void RawPacket(const void * c_pvData, int iSize);
		void ChatPacket(BYTE type, const char * format, ...);

#ifdef HANDSHAKE_PACKET_ANTI_FLOOD
	private:
		int				m_dwPacketAntiFloodPulse;
		DWORD			m_dwPacketAntiFloodCount;
	public:
		int				GetPacketAntiFloodPulse()				{ return m_dwPacketAntiFloodPulse; }
		DWORD			IncreasePacketAntiFloodCount()			{ return ++m_dwPacketAntiFloodCount; }
		void			SetPacketAntiFloodPulse(int dwPulse)	{ m_dwPacketAntiFloodPulse=dwPulse; }
		void			SetPacketAntiFloodCount(DWORD dwCount)	{ m_dwPacketAntiFloodCount=dwCount; }
#endif

#ifdef ENABLE_CHAR_SWITCH_LINGER
	// Karakter gecisi (char_switch.cpp): bekleyen (soketsiz) oturum + ayni baglanti uzerinde gecis
	public:
		enum ECharSwitchLinger
		{
			CS_LINGER_NONE,
			CS_LINGER_PENDING,	// soket koptu; DESC_MANAGER::DestroyClosed beklemeye cevirecek
			CS_LINGER_ON,		// soket yok, karakter oyunda bekliyor
		};

		struct SCharSwitch
		{
			BYTE			bLinger;
			bool			bHold;				// client yukleme ekraninda, ENTERGAME bekleniyor
			bool			bHoldBypass;		// hold sirasinda yukleme paketlerine izin ver
			bool			bCommitQueued;
			bool			bResultSwapped;
			BYTE			bLinkFails;			// yanlis anahtarla esleme denemesi sayisi
			DWORD			dwPartnerHandle;	// esli oturumun handle'i
			DWORD			adwToken[2];		// client'in yeniden eslemek icin tasidigi anahtar
			DWORD			dwExpire;			// bekleme bitis zamani (get_global_time)
			DWORD			dwArmTime;			// soket kopunca beklemeye gec (get_dword_time)
			DWORD			dwCommitUntil;
			DWORD			dwHoldTime;
			DWORD			dwLastSwitchTime;
			const char *	c_pszHoldMsg;

			SCharSwitch()
				: bLinger(CS_LINGER_NONE), bHold(false), bHoldBypass(false), bCommitQueued(false), bResultSwapped(false),
				bLinkFails(0), dwPartnerHandle(0), dwExpire(0), dwArmTime(0), dwCommitUntil(0), dwHoldTime(0), dwLastSwitchTime(0),
				c_pszHoldMsg(nullptr)
			{
				adwToken[0] = adwToken[1] = 0;
			}
		};

		SCharSwitch &	CS()				{ return m_CharSwitch; }
		bool			IsCSLinger() const	{ return m_CharSwitch.bLinger != CS_LINGER_NONE; }
		bool			IsCSHold() const	{ return m_CharSwitch.bHold; }
		// true: bu oturuma su an paket yazilmaz (soket yok ya da client yukleme ekraninda)
		bool			IsCSMuted() const	{ return m_CharSwitch.bLinger != CS_LINGER_NONE || (m_CharSwitch.bHold && !m_CharSwitch.bHoldBypass); }
		bool			IsCSTransportReleased() const { return m_CharSwitch.bLinger == CS_LINGER_ON; }

		void			CharSwitchCloseTransport();
		bool			CharSwitchGiveTransportTo(LPDESC pkTo);

	protected:
		SCharSwitch		m_CharSwitch;
#endif

};

#endif
//archive's 6b9a24beef838d9382c750a6b44ccdb4
