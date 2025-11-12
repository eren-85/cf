using UnityEngine;

/// <summary>
/// Oyuncu kontrolü - Y pozisyonu sabit, delik kontrolü
/// </summary>
public class PlayerController : MonoBehaviour
{
    [Header("Oyuncu Ayarları")]
    public float playerY = 0f;

    [Header("Delik Kontrolü")]
    public float currentHoleY = 0f;
    public float currentHoleHeight = 0f;
    public bool isMouseDown = false; // Public - Wall.cs erişebilmeli

    private GameManager gameManager;

    private void Start()
    {
        gameManager = GameManager.Instance;
        currentHoleY = transform.position.y;
    }

    private void Update()
    {
        if (!gameManager.isAlive) return;

        // Fare/dokunmatik kontrol
        HandleInput();

        // Delik büyüme/küçülme
        UpdateHoleSize();
    }

    private void HandleInput()
    {
        // Fare hareketi - delik Y pozisyonu
        if (Input.GetMouseButton(0) || Input.touchCount > 0)
        {
            Vector3 inputPos;
            if (Input.touchCount > 0)
            {
                inputPos = Input.GetTouch(0).position;
            }
            else
            {
                inputPos = Input.mousePosition;
            }

            Vector3 worldPos = Camera.main.ScreenToWorldPoint(inputPos);
            currentHoleY = worldPos.y;
        }

        // Tıklama durumu
        isMouseDown = Input.GetMouseButton(0) || Input.touchCount > 0;

        // Klavye shortcut'ları (debug için)
        if (Input.GetKeyDown(KeyCode.Q))
        {
            gameManager.ActivateBulletTime();
        }
        else if (Input.GetKeyDown(KeyCode.W))
        {
            // Acil Tünel - imprint zone'daki ilk duvara
            Wall targetWall = FindFirstWallInImprintZone();
            gameManager.ActivateAutoTunnel(targetWall);
        }
        else if (Input.GetKeyDown(KeyCode.E))
        {
            gameManager.ActivateHolePlus();
        }
        else if (Input.GetKeyDown(KeyCode.R) && !gameManager.isAlive)
        {
            gameManager.ResetGame();
        }
    }

    private void UpdateHoleSize()
    {
        float dt = Time.deltaTime;

        if (isMouseDown)
        {
            // Büyüt
            currentHoleHeight = Mathf.Clamp(
                currentHoleHeight + gameManager.holeGrowSpeed * dt,
                0f,
                gameManager.maxHoleSize
            );
        }
        else
        {
            // Küçült
            currentHoleHeight = Mathf.Clamp(
                currentHoleHeight - gameManager.holeShrinkSpeed * dt,
                0f,
                gameManager.maxHoleSize
            );
        }
    }

    private Wall FindFirstWallInImprintZone()
    {
        Wall[] walls = FindObjectsOfType<Wall>();
        float imprintLeft = gameManager.ScreenToWorldX(gameManager.imprintZoneLeft);
        float imprintRight = gameManager.ScreenToWorldX(gameManager.imprintZoneRight);

        foreach (Wall wall in walls)
        {
            float wallX = wall.transform.position.x;
            if (wallX > imprintLeft && wallX < imprintRight && !wall.isImprinted)
            {
                return wall;
            }
        }
        return null;
    }

    // Görsel ipucu için - mevcut delik çizgisini çiz
    private void OnDrawGizmos()
    {
        if (gameManager == null) return;

        Gizmos.color = new Color(0.47f, 0.78f, 1f, 0.8f);
        float halfHeight = Mathf.Max(gameManager.baseGap, currentHoleHeight) / 2f;
        Vector3 start = new Vector3(transform.position.x, currentHoleY - halfHeight, 0);
        Vector3 end = new Vector3(transform.position.x, currentHoleY + halfHeight, 0);
        Gizmos.DrawLine(start, end);
    }
}
